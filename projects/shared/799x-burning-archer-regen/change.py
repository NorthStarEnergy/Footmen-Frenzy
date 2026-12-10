"""Lower only nskf's base mana regeneration in the installed RC6-mass build."""
from pathlib import Path
import argparse
import copy
import hashlib
import importlib.util
import json
import shutil
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "build/799x-burning-archer-regen-v2"
MAPS = Path.home() / "Documents/Warcraft III/Maps"
PRIOR_NAME = "799X RC6 Mass Restored v1.w3x"
PRIOR_SHA = "972e9622000930c2614e6843d9ed20df92834c04cf9009694967403251a6d1c9"
TITLE = "799X RC6 Mass Archer Regen v2"
NAME = TITLE + ".w3x"
BASELINE = HERE / "release" / PRIOR_NAME
OUTPUT = STAGE / "build/799x" / NAME
sys.path.insert(0, str(ROOT / "tools"))
from map_archive import Archive, parse_object_data
from restore_rc6_item_text import dump
CFG = json.loads((ROOT / "tools.local.json").read_bytes())

# Reuse the previous feature's read-only full-archive enumeration and checkout
# preservation checks. That module performs no work at import time.
spec = importlib.util.spec_from_file_location(
    "mass_restore_checks", HERE.parent / "799x-rc6-mass/restore.py"
)
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def record(parsed, uid):
    found = [
        mods for group in parsed[1] for header, mods in group
        if (header[4:8] if header[4:8] != bytes(4) else header[:4]) == uid
    ]
    assert len(found) == 1, (uid, len(found))
    return found[0]


def field(mods, fid):
    found = [m for m in mods if m[0] == fid]
    assert len(found) == 1, (fid, len(found))
    return found[0]


def lower_regen(blob):
    parsed = parse_object_data(blob)
    assert dump(parsed) == blob
    archer = record(parsed, b"nskf")
    regen = field(archer, b"umpr")
    assert regen[1] in (1, 2) and struct.unpack("<f", regen[2])[0] == 2.0
    assert struct.unpack("<i", field(archer, b"umpi")[2])[0] == 150
    assert struct.unpack("<i", field(archer, b"umpm")[2])[0] == 150
    regen[2] = struct.pack("<f", 1.0)
    changed = dump(parsed)
    assert len(changed) == len(blob)
    assert sum(a != b for a, b in zip(changed, blob)) == 2
    assert dump(parse_object_data(changed)) == changed
    reverted = copy.deepcopy(parsed)
    field(record(reverted, b"nskf"), b"umpr")[2] = struct.pack("<f", 2.0)
    assert dump(reverted) == blob
    return changed


def verify_archer(a):
    unit = record(parse_object_data(a.read("war3map.w3u")), b"nskf")
    assert struct.unpack("<f", field(unit, b"umpr")[2])[0] == 1.0
    assert struct.unpack("<i", field(unit, b"umpi")[2])[0] == 150
    assert struct.unpack("<i", field(unit, b"umpm")[2])[0] == 150
    skin = record(parse_object_data(a.read("war3mapSkin.w3u")), b"nskf")
    assert not any(m[0] == b"umpr" for m in skin), "Skin overrides base regeneration."
    arrows = record(parse_object_data(a.read("war3map.w3a"), True), b"A0GM")
    rank_one = [m for m in arrows if m[0] == b"amcs" and struct.unpack_from("<ii", m[2]) == (1, 0)]
    assert len(rank_one) == 1 and struct.unpack("<i", rank_one[0][2][8:])[0] == 7
    skin_arrows = record(parse_object_data(a.read("war3mapSkin.w3a"), True), b"A0GM")
    assert not any(m[0] == b"amcs" for m in skin_arrows)


def prepare():
    assert not OUTPUT.exists(), "Do not overwrite an existing build."
    if not BASELINE.exists():
        active = MAPS / "Tests/799X/Shared Balance" / PRIOR_NAME
        assert sha(active) == PRIOR_SHA
        assert sha(MAPS / "799X" / PRIOR_NAME) == PRIOR_SHA
        BASELINE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(active, BASELINE)
    assert sha(BASELINE) == PRIOR_SHA
    STAGE.mkdir(parents=True, exist_ok=True)
    state = checks.protected_sources()
    (STAGE / "protected-workspace.json").write_text(json.dumps(state, indent=2), encoding="utf8")
    with Archive(CFG["stormlib"], BASELINE) as a:
        units = lower_regen(a.read("war3map.w3u"))
        jass = a.read("war3map.j")
        info = a.read("war3map.w3i")
    info = info[:28] + TITLE.encode() + info[info.index(0, 28):]
    src = HERE / "src"
    src.mkdir(exist_ok=True)
    for name, blob in (("war3map.w3u", units), ("war3map.w3i", info), ("war3map.j", jass)):
        (src / name).write_bytes(blob)
    meta = {
        "map_type": "799X", "release": PRIOR_NAME, "sha256": PRIOR_SHA,
        "source_overlay": True, "source_payloads": 3, "output": NAME,
        "change": "nskf umpr 2.0 to 1.0 mana/sec; no other gameplay changes.",
    }
    (HERE / "project.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
    project = STAGE / "projects/799x"
    (project / "release").mkdir(parents=True, exist_ok=True)
    shutil.copy2(BASELINE, project / "release" / PRIOR_NAME)
    shutil.copytree(src, project / "src", dirs_exist_ok=True)
    shutil.copy2(HERE / "project.json", project / "project.json")
    shutil.copy2(ROOT / "tools.local.json", STAGE / "tools.local.json")
    print("Staged nskf.umpr: 2.0 -> 1.0; current JASS preserved byte-for-byte.")


def build():
    spec = importlib.util.spec_from_file_location("archer_repository_builder", ROOT / "tools/build_map.py")
    builder = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(builder)
    builder.ROOT = STAGE
    builder.build("799x", NAME)


def verify():
    assert sha(BASELINE) == PRIOR_SHA
    with Archive(CFG["stormlib"], BASELINE) as a, Archive(CFG["stormlib"], OUTPUT) as b:
        assert b.read("war3map.w3u") == lower_regen(a.read("war3map.w3u"))
        assert b.read("war3map.j") == a.read("war3map.j")
        verify_archer(b)
        for name in ("war3map.j", "war3map.w3u", "war3map.w3i", "(attributes)", "(listfile)"):
            for arc in (a, b):
                try:
                    arc.read(name)
                except KeyError:
                    pass
        names = checks.enumerate_entries(a)
        changed = []
        for name in names:
            if name in ("(attributes)", "(listfile)", "(signature)"):
                continue
            if a.read(name) != b.read(name):
                changed.append(name)
        assert sorted(changed) == ["war3map.w3i", "war3map.w3u"], changed
        assert len(checks.enumerate_entries(b)) == len(names)
    assert checks.protected_sources() == json.loads((STAGE / "protected-workspace.json").read_bytes())
    result = {
        "output": NAME, "sha256": sha(OUTPUT), "baseline_sha256": PRIOR_SHA,
        "unit": "nskf", "field": "umpr", "old_mana_per_second": 2.0, "new_mana_per_second": 1.0,
        "starting_mana": 150, "maximum_mana": 150, "arrow_mana_cost": 7,
        "skin_override": False, "jass_byte_identical": True,
        "all_original_archive_entries_checked": len(names),
        "changed_payloads": changed, "only_two_unit_payload_bytes_differ": True,
        "reversing_one_field_exactly_recovers_previous_unit_payload": True,
        "existing_workspace_sources_untouched": True,
        "live_game_test": False, "verified": True,
    }
    evidence = HERE / "evidence"
    evidence.mkdir(exist_ok=True)
    (evidence / "verification.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    shutil.copy2(OUTPUT.with_suffix(".verification.json"), evidence / "builder-verification.json")
    print(json.dumps(result, indent=2))


def delivery():
    expected = json.loads((HERE / "evidence/verification.json").read_bytes())["sha256"]
    directories = [MAPS / "Tests/799X/Shared Balance", MAPS / "799X"]
    result = {"output": NAME, "sha256": expected, "installed": [], "preserved_predecessors": []}
    for folder in directories:
        active = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in (".w3x", ".w3m")]
        assert len(active) == 1 and active[0].name == NAME
        assert sha(active[0]) == expected
        result["installed"].append(str(active[0]))
    for folder in (directories[0] / "Test Archives", MAPS / "Archive/799X"):
        copies = [p for p in folder.rglob(PRIOR_NAME) if sha(p) == PRIOR_SHA]
        assert copies, folder
        result["preserved_predecessors"].append(str(max(copies, key=lambda p: p.stat().st_mtime)))
    assert checks.protected_sources() == json.loads((STAGE / "protected-workspace.json").read_bytes())
    result["live_game_test"] = False
    (HERE / "evidence/delivery.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("prepare", "build", "verify", "delivery"))
    action = parser.parse_args().action
    {"prepare": prepare, "build": build, "verify": verify, "delivery": delivery}[action]()
