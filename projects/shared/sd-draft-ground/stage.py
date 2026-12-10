"""Apply the portrait fix last to a Build-Map staging tree for an active map."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import sys

from portraits import portrait_layers, register_art, remember_eligible

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from map_archive import Archive


def once(data, old, new):
    if data.count(old) != 1:
        raise ValueError(f"Expected a unique anchor: {old[:80]!r}")
    return data.replace(old, new)


def board_source(script):
    start = script.index(b"function SDGroundEnabled takes")
    end = script.index(b"endfunction", script.index(b"function SDGroundPick takes"))
    globals_start = script.index(b"integer array SDGroundCount")
    last = b"timer SDGroundTimer = null"
    return script[globals_start:script.index(last) + len(last)], script[start:end + len(b"endfunction")]


def editor_ffa(wct):
    offset = wct.index(0, 4) + 1
    length, = struct.unpack_from("<I", wct, offset)
    start = offset + 4
    if wct[start + length - 1] != 0:
        raise ValueError("Unrecognized compact FFA editor source")
    runtime = wct[start:start + length - 1]
    if b"function SDGroundDraw takes" in runtime:
        runtime = portrait_layers(runtime)
    else:
        # The compact editor has the earlier tavern with no Random stock entry.
        source = (ROOT / "projects/ffa/src/war3map.j").read_bytes().replace(b"\r\n", b"\n")
        declarations, board = board_source(source)
        newline = b"\r\n" if b"\r\n" in runtime else b"\n"
        runtime = runtime.replace(b"\r\n", b"\n")
        runtime = once(runtime, b"\nendglobals\n", b"\n" + declarations + b"\nendglobals\n\n" + board + b"\n")
        old = runtime[runtime.index(b"function SF_AcceptHero takes"):]
        old = old[:old.index(b"endfunction")]
        new = once(old, b"    local integer ownerId", b"    local integer i = 1\n    local integer ownerId")
        hook = source[source.index(b"function SF_AcceptHero takes"):]
        hook = hook[hook.index(b"    loop"):hook.index(b"    set SF_Picked[ownerId]=true")]
        if b"call SDGroundRemember(" not in hook or b"call SDGroundPick(" not in hook:
            raise ValueError("FFA editor and runtime draft hooks diverged")
        runtime = once(runtime, old, once(new, b"    set SF_Picked[ownerId]=true", hook + b"    set SF_Picked[ownerId]=true"))
        runtime = runtime.replace(b"\n", newline)
    return wct[:offset] + struct.pack("<I", len(runtime) + 1) + runtime + b"\0" + wct[start + length:]


def editor_799x(read, script, parent_hash, title):
    runtime_name = "source_roundtrip/FF_Runtime.j"
    globals_name = "source_roundtrip/globals.j"
    originals = {name: read(name) for name in (runtime_name, globals_name)}
    runtime = originals[runtime_name].replace(b"\r\n", b"\n")
    globals_src = originals[globals_name].replace(b"\r\n", b"\n")
    packed = script.replace(b"\r\n", b"\n")
    if b"function SDGroundDraw takes" in runtime:
        runtime = remember_eligible(portrait_layers(runtime))
    else:
        # Earlier releases packed the board only in the generated script.
        declarations, board = board_source(packed)
        globals_src = once(globals_src, b"\nendglobals", b"\n" + declarations + b"\nendglobals")
        first = re.search(rb"(?m)^function ", runtime).start()
        runtime = runtime[:first] + board + b"\n\n" + runtime[first:]
        for func, anchor, expanded in [
            (b"DraftRefreshPub", b"        if not DraftTaken[team*256+i] and DraftEligible(team,id) then",
             b"        if not DraftTaken[team*256+i] and DraftEligible(team,id) then\n            call SDGroundRemember(team, id)"),
            (b"FF_AcceptStartingHero", b"        set udg_herO[udg_temp_playernumber]=udg_temp_unit",
             b"        set udg_herO[udg_temp_playernumber]=udg_temp_unit\n        call SDGroundPick(udg_temp_playernumber, GetUnitTypeId(udg_temp_unit), randomPick)"),
            (b"FFRandom_Pick", b"        call FF_AcceptStartingHero(hero)",
             b"        set SDGroundRolling[pn] = true\n        call FF_AcceptStartingHero(hero)\n        set SDGroundRolling[pn] = false"),
        ]:
            start = runtime.index(b"function " + func + b" takes")
            end = runtime.index(b"endfunction", start)
            if expanded not in packed:
                raise ValueError(f"Unexpected compiled hook for {func!r}")
            runtime = runtime[:start] + once(runtime[start:end], anchor, expanded) + runtime[end:]
    wct = read("war3map.wct")
    manifest = json.loads(read("FF_SOURCE_MANIFEST.json"))
    result = {}
    for name, content, key in [(runtime_name, runtime, "runtime_sha256"), (globals_name, globals_src, "globals_sha256")]:
        original = originals[name]
        if b"\r\n" in original:
            content = content.replace(b"\n", b"\r\n")
        def record(raw):
            return struct.pack("<I", len(raw) + 1) + raw + b"\0"
        wct = once(wct, record(original), record(content))
        manifest[key] = hashlib.sha256(content).hexdigest()
        result[name] = content
    manifest.update(runtime_functions=len(re.findall(rb"(?m)^function ", runtime)),
                    source_map_sha256=parent_hash, revision=title,
                    compiled_source_sha256=hashlib.sha256(script).hexdigest(), engine_playtest=False)
    result["war3map.wct"] = wct
    result["FF_SOURCE_MANIFEST.json"] = (json.dumps(manifest, indent=2) + "\n").encode()
    return result


def apply(stage, project, title):
    folder = stage / "projects" / project
    meta = json.loads((folder / "project.json").read_text())
    dll = json.loads((stage / "tools.local.json").read_text())["stormlib"]
    src = folder / "src"
    parent = folder / "release" / meta["release"]
    with Archive(dll, parent) as archive:
        def read(name):
            path = src / name
            return path.read_bytes() if path.is_file() else archive.read(name.replace("/", "\\"))
        info = read("war3map.w3i")
        old_title = info[28:info.index(0, 28)]
        new_title = title.encode()
        script = portrait_layers(read("war3map.j"))
        if project == "799x":
            script = remember_eligible(script)
        script = once(script, b'call SetMapName("' + old_title + b'")', b'call SetMapName("' + new_title + b'")')
        result = {"war3map.j": script, "war3map.imp": register_art(read("war3map.imp")),
                  "war3map.w3i": info[:28] + new_title + info[28 + len(old_title):],
                  "war3map.wts": once(read("war3map.wts"), old_title, new_title)}
        if project == "799x":
            result.update(editor_799x(read, script, meta["sha256"], title))
        elif project == "ffa":
            result["war3map.wct"] = editor_ffa(read("war3map.wct"))
    for name, data in result.items():
        path = src / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=Path)
    parser.add_argument("project", choices=("799x", "solo", "ffa"))
    parser.add_argument("title")
    args = parser.parse_args()
    apply(args.stage, args.project, args.title)
