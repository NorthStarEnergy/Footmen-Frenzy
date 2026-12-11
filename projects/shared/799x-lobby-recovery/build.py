"""Repack the later 799X balance changes on the archive proven to enter a match."""
import importlib.util
import json
from pathlib import Path
import re
import shutil

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "build/799x-lobby-recovery"
spec = importlib.util.spec_from_file_location(
    "timing", HERE.parent / "solo-ffa-tech-timing/build.py"
)
timing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(timing)

BASE = "799X RC6 Hero Test 1.w3x"
BASE_SHA = "e9c14c3cdf38a1bc45b88bccfba17f4a504bc889f34f5de0bee36641f1c00b0e"
DONOR = "799X RC6 Shared Balance v8.w3x"
DONOR_SHA = "86d879a54e01a0e999342614523847654c1254c0d33b5c72c448809b8372997b"
FILES = (
    "war3map.j", "war3map.w3i", "war3map.w3a", "war3mapSkin.w3a",
    "war3map.w3u", "war3mapSkin.w3u", "war3map.w3h", "war3mapSkin.w3h",
    "war3map.w3t", "war3mapSkin.w3t", "war3map.w3q", "war3mapSkin.w3q",
    "war3map.wts", "war3map.imp", r"Splats\LightningData.slk",
    r"Units\CommandFunc.txt", r"Units\CommandStrings.txt", r"Units\NeutralAbilityFunc.txt",
)
BOARD = b"constant boolean FF_CFG_TAVERNS_PER_PLAYER = "


def source(name, sha):
    folder = timing.MAPS / "Tests/799X/Shared Balance"
    for path in folder.rglob(name):
        if timing.support.sha(path) == sha:
            return path
    raise FileNotFoundError(f"No verified copy of {name}")


def inventory(archive):
    # Resolve known names first; remaining entries keep their original block IDs.
    for name in FILES:
        timing.support.optional(archive, name)
    entries = timing.support.checks.enumerate_entries(archive)
    return {n.casefold(): n for n in entries if not n.startswith("(")}


def identity(script, title):
    edited, count = re.subn(
        rb'(?m)^(    call SetMapName\(")[^"\r\n]+("\))',
        lambda m: m[1] + title.encode("ascii") + m[2], script,
    )
    assert count == 1
    return edited


def build(name, before_path, payloads):
    # Use a separate build root for each variant; never overwrite a sibling's overlay.
    variant = STAGE / name
    stage = variant / "projects/799x"
    src = stage / "src"
    src.mkdir(parents=True, exist_ok=True)
    baseline = stage / "release" / BASE
    baseline.parent.mkdir(exist_ok=True)
    if not baseline.exists():
        shutil.copy2(before_path, baseline)
    assert timing.support.sha(baseline) == BASE_SHA
    for entry, blob in payloads.items():
        path = src / entry.replace("\\", "/")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(blob)
    meta = dict(map_type="799X", release=BASE, sha256=BASE_SHA)
    (stage / "project.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
    shutil.copy2(ROOT / "tools.local.json", variant / "tools.local.json")
    output = variant / "build/799x" / (name + ".w3x")
    if not output.exists():
        timing.support.build_map.ROOT = variant
        timing.support.build_map.build("799x", output.name)
    with timing.Archive(timing.DLL, before_path) as before, timing.Archive(timing.DLL, output) as after:
        b, n = inventory(before), inventory(after)
        assert b.keys() <= n.keys(), b.keys() - n.keys()
        changed = {k for k in b if before.read(b[k]) != after.read(n[k])} | (n.keys() - b.keys())
        assert changed == set(payloads)
        assert all(after.read(entry) == blob for entry, blob in payloads.items())
    print(output)
    return output


def main():
    base, donor = source(BASE, BASE_SHA), source(DONOR, DONOR_SHA)
    with timing.Archive(timing.DLL, base) as before, timing.Archive(timing.DLL, donor) as after:
        b, n = inventory(before), inventory(after)
        assert b.keys() <= n.keys(), b.keys() - n.keys()
        changed = {k for k in b if before.read(b[k]) != after.read(n[k])} | (n.keys() - b.keys())
        assert changed <= {f.casefold() for f in FILES}, changed
        print("All changed balance donor payloads:", sorted(changed))
        original = before.read("war3map.j")
        assert original.count(BOARD + b"false") == 1
        isolated = original.replace(BOARD + b"false", BOARD + b"true")
        info = before.read("war3map.w3i")
        title = "799X RC6 Tavern Load Probe"
        build(title, base, {"war3map.j": identity(isolated, title),
                            "war3map.w3i": info[:28] + title.encode() + info[info.index(0, 28):]})
        title = "799X RC6 Balance Recovery"
        payloads = {k: after.read(n[k]) for k in changed}
        assert BOARD + b"true" in payloads["war3map.j"]
        payloads["war3map.j"] = identity(payloads["war3map.j"], title)
        info = payloads["war3map.w3i"]
        payloads["war3map.w3i"] = info[:28] + title.encode() + info[info.index(0, 28):]
        build(title, base, payloads)


if __name__ == "__main__":
    main()
