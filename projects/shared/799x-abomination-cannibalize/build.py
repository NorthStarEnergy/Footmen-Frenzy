"""Add a dedicated native Cannibalize to regular and Dark Abomination."""

import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "build/799x-abomination-cannibalize-v5"
MAPS = Path.home() / "Documents/Warcraft III/Maps"
ACTIVE = MAPS / "Tests/799X/Shared Balance"
PRIOR = "799X RC6 Mass Tooltip Review v4.w3x"
PRIOR_SHA = "932b849a627b4ecfcf0238a086c41af0bbc175e99cb6f26101321d16f7c7e44b"
TITLE = "799X RC6 Mass Cannibalize v5"
NAME = TITLE + ".w3x"
BASE = HERE / "release" / PRIOR
OUTPUT = STAGE / "build/799x" / NAME
ABILITY = "AcAb"
UNITS = ("uabo", "u009")

sys.path.insert(0, str(ROOT / "tools"))
import build_map
from map_archive import Archive, parse_object_data
from restore_rc6_item_text import dump
from wiki.atlas import ability_command, stock_data
from wiki.map_values import object_records, string_table

CFG = json.loads((ROOT / "tools.local.json").read_bytes())
spec = importlib.util.spec_from_file_location("mass_archive_checks", HERE.parent / "799x-rc6-mass/restore.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)
spec = importlib.util.spec_from_file_location("object_editor", HERE.parent / "hero-balance-set-5/build.py")
editor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(editor)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def optional(a, name):
    try:
        return a.read(name)
    except KeyError:
        return None


def merged(a, ext):
    return object_records(lambda n: optional(a, n), ext, string_table(a.read("war3map.wts")))


def cell(objects, uid, fid, level=0, column=0):
    return objects[uid][1][fid, level, column].value


def choose_slot(a):
    abilities, units = merged(a, "w3a"), merged(a, "w3u")
    stock, _, _, _, _ = stock_data(lambda n: optional(a, n))
    objects = {
        ("abilities", uid): {"parent": parent, "fields": [(*k, v.value) for k, v in fields.items()]}
        for uid, (parent, fields) in abilities.items()
    }
    assert ABILITY not in abilities and ("abilities", ABILITY) not in stock
    result = {}
    for uid in UNITS:
        kit = cell(units, uid, "uabi").split(",")
        assert "Acan" not in kit
        existing = {spell: ability_command(spell, objects, stock, True).get("cast", {}) for spell in kit}
        busy_slots = {(cmd.get("x", 0), cmd.get("y", 0)) for cmd in existing.values() if "x" in cmd or "y" in cmd}
        busy_keys = {cmd["key"] for cmd in existing.values() if "key" in cmd}
        first = next((x, 2, key) for x, key in enumerate("ZXCV")
                     if (x, 2) not in busy_slots and key not in busy_keys)
        assert first == (2, 2, "C"), (uid, first, existing)
        result[uid] = {"existing": existing, "first_free": {"x": first[0], "y": first[1], "key": first[2]}}
    return result


def base_panel_ids(jass):
    template = r"(?m)^set udg_(spawn_unit|base_type)\[(\d+)\]='(.{4})'"
    slots = {"spawn_unit": {}, "base_type": {}}
    for array, slot, rawcode in re.findall(template, jass):
        slots[array][int(slot)] = rawcode
    chosen = {slots["base_type"][i]: uid for i, uid in slots["spawn_unit"].items() if uid in UNITS}
    assert len(chosen) == 4 and set(chosen.values()) == set(UNITS), chosen
    return chosen


def assemble(a):
    jass = a.read("war3map.j")
    assert not re.search(rb"\bAcAb\b", jass)
    originals = {name: a.read(name) for name in (
        "war3map.w3a", "war3mapSkin.w3a", "war3map.w3u", "war3mapSkin.w3u"
    )}
    records = {name: editor.Objects(blob, name.endswith(".w3a")) for name, blob in originals.items()}
    skills = records["war3map.w3a"]
    skills.clone("Acan", ABILITY)
    assert ABILITY in skills.idx
    for fid, kind, value, pointer in (("Can1", 2, 48.0, 1), ("Can2", 2, 1200.0, 2),
                                       ("adur", 2, 25.0, 0), ("ahdu", 2, 25.0, 0)):
        skills.set(ABILITY, fid, 1, kind, value, pointer)
    skills.set(ABILITY, "achd", 0, 0, 0)
    skills.set(ABILITY, "areq", 0, 3, "")
    skills.set(ABILITY, "alev", 0, 0, 1)
    skills.set(ABILITY, "acdn", 1, 2, 0.0)
    skills.set(ABILITY, "amcs", 1, 0, 0)
    skill_skin = records["war3mapSkin.w3a"]
    skill_skin.clone("Acan", ABILITY)
    for fid, rank, kind, value in (
        ("anam", 0, 3, "Cannibalize"), ("ahky", 0, 3, "C"),
        ("abpx", 0, 0, 2), ("abpy", 0, 0, 2),
        ("aart", 0, 3, r"ReplaceableTextures\CommandButtons\BTNCannibalize.blp"),
        ("atp1", 1, 3, "|cffffcc00C|r Cannibalize"),
        ("aub1", 1, 3, "Consume a nearby corpse to heal 48 HP per second for up to 25 seconds (up to 1,200 HP)."),
    ):
        skill_skin.set(ABILITY, fid, rank, kind, value)
    # Keep the original Cannibalize unchanged for every other user.
    units = records["war3map.w3u"]
    for uid in UNITS:
        units.set(uid, "uabi", 0, 3, units.string(uid, "uabi") + "," + ABILITY)
    current = merged(a, "w3u")
    skin = records["war3mapSkin.w3u"]
    heal = "|n|n|cffffcc00C|r Cannibalize: consume a nearby corpse to heal up to 1,200 HP over 25 seconds."
    skin.set("uabo", "utub", 0, 3, "Heavy undead melee unit. Attacks land units." + heal)
    skin.set("u009", "utub", 0, 3,
             "Heavy undead melee unit with cleaving attacks, Disease Cloud, and spell resistance. Attacks land units." + heal)
    for rawcode in base_panel_ids(jass.decode("utf-8-sig")):
        before = cell(current, rawcode, "utub")
        assert "Cannibalize" not in before and re.search(r"Spawn interval\|r (7|7.5)s", before), (rawcode,before)
        skin.set(rawcode, "utub", 0, 3, before + heal)
    # Give both new records the correct custom ID in modification end markers.
    for obj in (skills, skill_skin):
        for mod in obj.idx[ABILITY][1]:
            mod[3] = ABILITY.encode()
    updated = {name: obj.encode() for name, obj in records.items()}
    assert all(dump(parse_object_data(blob, name.endswith(".w3a"))) == blob for name, blob in updated.items())
    return jass, updated


def build():
    assert not OUTPUT.exists()
    if not BASE.exists():
        assert sha(ACTIVE / PRIOR) == sha(MAPS / "799X" / PRIOR) == PRIOR_SHA
        BASE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ACTIVE / PRIOR, BASE)
    assert sha(BASE) == PRIOR_SHA
    before = checks.protected_sources()
    with Archive(CFG["stormlib"], BASE) as a:
        slots = choose_slot(a)
        jass, payloads = assemble(a)
        info = a.read("war3map.w3i")
    payloads["war3map.j"] = jass
    payloads["war3map.w3i"] = info[:28] + TITLE.encode() + info[info.index(0, 28):]
    src = HERE / "src"
    src.mkdir(exist_ok=True)
    for name, blob in payloads.items():
        (src / name).write_bytes(blob)
    project = STAGE / "projects/799x"
    (project / "release").mkdir(parents=True, exist_ok=True)
    shutil.copy2(BASE, project / "release" / PRIOR)
    shutil.copytree(src, project / "src", dirs_exist_ok=True)
    shutil.copy2(ROOT / "tools.local.json", STAGE / "tools.local.json")
    metadata = dict(map_type="799X", release=PRIOR, sha256=PRIOR_SHA, output=NAME, source_overlay=True)
    (HERE / "project.json").write_text(json.dumps(metadata, indent=2), encoding="utf8")
    shutil.copy2(HERE / "project.json", project / "project.json")
    build_map.ROOT = STAGE
    build_map.build("799x", NAME)
    with Archive(CFG["stormlib"], BASE) as old, Archive(CFG["stormlib"], OUTPUT) as new:
        for name, blob in payloads.items():
            assert new.read(name) == blob
        old_skills, skills = merged(old, "w3a"), merged(new, "w3a")
        old_units, units = merged(old, "w3u"), merged(new, "w3u")
        assert skills.pop(ABILITY)[0] == "Acan"
        assert skills == old_skills
        skills = merged(new, "w3a")
        assert cell(skills, ABILITY, "Can1", 1, 1) == 48.0
        assert cell(skills, ABILITY, "Can2", 1, 2) == 1200.0
        assert cell(skills, ABILITY, "adur", 1) == cell(skills, ABILITY, "ahdu", 1) == 25.0
        assert cell(skills, ABILITY, "achd") == 0
        assert cell(skills, ABILITY, "areq") == ""
        assert {f: cell(skills, ABILITY, f) for f in ("ahky", "abpx", "abpy")} == {
            "ahky": "C", "abpx": 2, "abpy": 2,
        }
        assert units.keys() == old_units.keys()
        touched = set(UNITS) | base_panel_ids(jass.decode("utf-8-sig")).keys()
        for uid, (parent, fields) in units.items():
            expected_parent, previous = old_units[uid]
            assert parent == expected_parent
            changes = {k for k in fields.keys() | previous.keys() if fields.get(k) != previous.get(k)}
            expected = {("uabi", 0, 0), ("utub", 0, 0)} if uid in UNITS else (
                {("utub", 0, 0)} if uid in touched else set()
            )
            assert changes == expected, (uid, changes)
            if uid in UNITS:
                assert cell(units, uid, "uabi") == cell(old_units, uid, "uabi") + "," + ABILITY
        internal = {"(attributes)", "(listfile)", "(signature)"}
        for entry in set(payloads) | internal:
            optional(old, entry)
            optional(new, entry)
        names = checks.enumerate_entries(old)
        changed = [n for n in names if n not in internal and old.read(n) != new.read(n)]
        assert {n.casefold() for n in changed} == {n.casefold() for n in payloads if n != "war3map.j"}
        assert {n.casefold() for n in names} == {n.casefold() for n in checks.enumerate_entries(new)}
    assert checks.protected_sources() == before
    evidence = HERE / "evidence"
    evidence.mkdir(exist_ok=True)
    report = dict(output=NAME, sha256=sha(OUTPUT), predecessor_sha256=PRIOR_SHA,
                  unit_slots=slots, ability=ABILITY, native_parent="Acan", heal_per_second=48,
                  duration_seconds=25, maximum_heal=1200, requires_corpse=True,
                  changed_payloads=changed, original_entries_checked=len(names),
                  jass_unchanged=True, live_game_test=False)
    (evidence / "verification.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report, indent=2))


def delivery():
    evidence = HERE / "evidence"
    expected = json.loads((evidence / "verification.json").read_bytes())["sha256"]
    installed, archived = [], []
    for folder in (ACTIVE, MAPS / "799X"):
        active = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in (".w3x", ".w3m")]
        assert len(active) == 1 and active[0].name == NAME and sha(active[0]) == expected
        installed.append(str(active[0]))
    for folder in (ACTIVE / "Test Archives", MAPS / "Archive/799X"):
        matches = [p for p in folder.rglob(PRIOR) if sha(p) == PRIOR_SHA]
        assert matches, folder
        archived.append(str(matches[0]))
    report = dict(sha256=expected, installed=installed, preserved=archived)
    (evidence / "delivery.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify-install"]:
        delivery()
    else:
        assert not sys.argv[1:], "Use no arguments to build or --verify-install."
        build()
