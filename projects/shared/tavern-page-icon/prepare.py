"""Stage the starting tavern's Next page artwork on an existing playable map."""
import argparse
import json
import re
import shutil
import struct
import sys
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
from map_archive import Archive
from restore_rc6_item_text import dump, parse

BOOK = rb"ReplaceableTextures\CommandButtons\BTN_cr_RIGHTbooK.blp"


def page_art(data, button):
    table = parse(data)
    if dump(table) != data:
        raise ValueError("Unit table did not roundtrip")
    [mods] = [mods for group in table[1] for ids, mods in group if ids[4:8] == button]
    [icon] = [mod for mod in mods if mod[0] == b"uico" and mod[1] == 3]
    icon[2] = BOOK + b"\0"
    return dump(table)


def price_art(script, button):
    # The extra icon lookup is keyed by sold unit. Other page buttons share its old artwork.
    pattern = rb"""(SaveStr\(PF_prices,3,'""" + button + rb"""',")[^"\r\n]+("\))"""
    updated, count = re.subn(pattern, lambda m: m[1] + BOOK.replace(b"\\", b"\\\\") + m[2], script)
    if count != 1:
        raise ValueError(f"Expected one icon lookup for {button!r}, found {count}")
    return updated


def once(data, old, new):
    if data.count(old) != 1:
        raise ValueError("Expected exactly one copy of the original map title or editor record")
    return data.replace(old, new)


def editor_record(data):
    return struct.pack("<I", len(data) + 1) + data + b"\0"


def prepare(project, parent, stage, title):
    config = json.loads((ROOT / "tools.local.json").read_text(encoding="utf-8-sig"))
    meta = json.loads((ROOT / "projects" / project / "project.json").read_text())
    meta.update(release=parent.name, sha256=sha256(parent.read_bytes()).hexdigest())
    button = b"hPgN" if project == "ffa" else b"hTNP"
    with Archive(config["stormlib"], parent) as archive:
        for path in (BOOK, BOOK.replace(b"CommandButtons\\BTN", b"CommandButtonsDisabled\\DISBTN")):
            if not archive.read(path.decode()).startswith(b"BLP"):
                raise ValueError(f"Missing shop artwork {path!r}")
        script = archive.read("war3map.j")
        if project != "ffa":
            script = price_art(script, button)
        old, new = parent.stem.encode(), title.encode()
        files = {"war3map.w3u": page_art(archive.read("war3map.w3u"), button),
                 "war3map.j": once(script, old, new),
                 "war3map.w3i": once(archive.read("war3map.w3i"), old, new),
                 "war3map.wts": once(archive.read("war3map.wts"), old, new)}
        if project == "799x":
            name = r"source_roundtrip\FF_Runtime.j"
            before = archive.read(name)
            files[name] = price_art(before, button)
            files["war3map.wct"] = once(archive.read("war3map.wct"), editor_record(before), editor_record(files[name]))
            manifest = json.loads(archive.read("FF_SOURCE_MANIFEST.json"))
            manifest.update(compiled_source_sha256=sha256(files["war3map.j"]).hexdigest(),
                            runtime_sha256=sha256(files[name]).hexdigest(), revision=title,
                            source_map_sha256=meta["sha256"], engine_playtest=False)
            files["FF_SOURCE_MANIFEST.json"] = (json.dumps(manifest, indent=2)+"\n").encode()

    folder = stage / "projects" / project
    (folder / "release").mkdir(parents=True, exist_ok=True)
    shutil.copyfile(parent, folder / "release" / parent.name)
    for name, data in files.items():
        dest = folder / "src" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    (folder / "project.json").write_text(json.dumps(meta, indent=2))
    for name in ("Build-Map.ps1", "tools.local.json", "tools/build_map.py", "tools/map_archive.py", "tools/Install-Wc3Map.ps1"):
        dest = stage / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, dest)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("project", choices=("799x","solo","ffa"))
    cli.add_argument("parent", type=Path)
    cli.add_argument("stage", type=Path)
    cli.add_argument("title")
    args = cli.parse_args()
    prepare(args.project, args.parent, args.stage, args.title)
