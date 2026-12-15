"""Make a verified League v2 from the complete v1 archive, preserving all other gameplay."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import struct
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(HERE.parent / "799x-rc6-mass")]
from map_archive import Archive, parse_object_data
from restore import enumerate_entries
from wiki.map_values import string_table

V1 = json.loads((HERE.parent / "799x-w-rewards/rebuild.json").read_bytes())
TITLE = "799X W-RC6 Rewards v2"
ITEMS = "war3map.w3t"
STRINGS = "war3map.wts"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def change_price(data):
    expected = parse_object_data(data)
    fields = [f for ids, mods in expected[1][1] if ids[4:8] == b"I002"
              for f in mods if f[0] == b"igol"]
    require(len(fields) == 1 and fields[0][1:3] == [0, struct.pack("<i", 50000)],
            "Expected exactly one 50,000-gold Ring")
    field = fields[0]
    old = b"igol" + struct.pack("<i", 0) + field[2] + field[3]
    require(data.count(old) == 1, "Ambiguous Ring price encoding")
    field[2] = struct.pack("<i", 40000)
    updated = data.replace(old, old[:8] + field[2] + field[3])
    require(parse_object_data(updated) == expected, "Unexpected item edit")
    return updated


def members(mpq):
    for name in (ITEMS, STRINGS, "war3map.j", "war3map.w3u", "(listfile)", "(attributes)", "(signature)"):
        try:
            mpq.read(name)
        except KeyError:
            pass
    return set(enumerate_entries(mpq))


def build(base, folder):
    dll = json.loads((ROOT / "tools.local.json").read_bytes())["stormlib"]
    require(sha(base.read_bytes()) == V1["sha256"], "Expected the original League Rewards v1")
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / (TITLE + ".w3x")
    require(not target.exists(), "Choose an empty output folder to preserve prior builds")
    with Archive(dll, base) as source, tempfile.TemporaryDirectory(dir=folder) as temp:
        old = source.read(STRINGS)
        expected = {ITEMS: change_price(source.read(ITEMS)),
                    STRINGS: old.replace(Path(V1["output"]).stem.encode(), TITLE.encode())}
        require(string_table(expected[STRINGS]) == {**string_table(old), 1: TITLE}, "Title edit")
        staged = Path(temp) / target.name
        shutil.copyfile(base, staged)
        with Archive(dll, staged, writable=True) as result:
            for name, data in expected.items():
                path = Path(temp) / name
                path.write_bytes(data)
                result.add(name, path)
        with Archive(dll, staged) as result:
            names = members(source)
            require(names == members(result) and len(names) == 1445, "Archive membership changed")
            changed = sorted(n for n in names if result.read(n) != source.read(n))
            require(set(changed) - {"(attributes)"} == set(expected), changed)
            for name, data in expected.items():
                require(result.read(name) == data, "Roundtrip failed for " + name)
            script = sha(result.read("war3map.j"))
        staged.rename(target)
    return dict(output=target.name, sha256=sha(target.read_bytes()), base_sha256=V1["sha256"],
                archive_entries=len(names), changed_entries=changed, jass_sha256=script,
                ring_id="I002", gold_before=50000, gold_after=40000, live_test=False)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("base", type=Path)
    parser.add_argument("--output", type=Path, default=ROOT / "build/799x-w-rewards-v2")
    args = parser.parse_args()
    receipt = json.dumps(build(args.base, args.output), indent=2) + "\n"
    (args.output / "verification.json").write_text(receipt, encoding="utf-8")
    print(receipt)
