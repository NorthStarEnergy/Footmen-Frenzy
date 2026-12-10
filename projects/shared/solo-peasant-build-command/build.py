"""Move the playable Solo Peasant's native Build menu away from 799X Blink."""

import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil
import struct
import sys
from zipfile import ZipFile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "build/solo-peasant-build-command-v4"
MAPS = Path.home() / "Documents/Warcraft III/Maps"
ACTIVE = MAPS / "Tests/Solo Foots/Shared Balance"
FULL = MAPS / "Tests/799X/Shared Balance/799X RC6 Mass Tooltip Review v4.w3x"
PRIOR = "Solo Foots Spell Fixes v3.w3x"
PRIOR_SHA = "3d5929834fd7c2c050bebf6736bd181ae6ad4fc9ac99e61ec9e79070aabd28b3"
FULL_SHA = "932b849a627b4ecfcf0238a086c41af0bbc175e99cb6f26101321d16f7c7e44b"
TITLE = "Solo Foots Peasant Hotkeys v4"
NAME = TITLE + ".w3x"
BASE = HERE / "release" / PRIOR
OUTPUT = STAGE / "build/solo" / NAME

sys.path.insert(0, str(ROOT / "tools"))
import build_map
from map_archive import Archive, parse_object_data
from restore_rc6_item_text import dump
from wiki.atlas import ability_command, ini, stock_data
from wiki.import_game_data import CACHE, GAME_LOCATION, game_reader
from wiki.map_values import object_records, string_table

CFG = json.loads((ROOT / "tools.local.json").read_bytes())
spec = importlib.util.spec_from_file_location("archive_checks", HERE.parent / "799x-rc6-mass/restore.py")
checks = importlib.util.module_from_spec(spec)
spec.loader.exec_module(checks)

FUNCTION_FILE = r"Units\CommandFunc.txt"
STRINGS_FILE = r"Units\CommandStrings.txt"
NEUTRAL_FILE = r"Units\NeutralAbilityFunc.txt"
PROFILES = (FUNCTION_FILE, STRINGS_FILE, NEUTRAL_FILE)
PEASANT = "h000"
FROM_FULL = "AIbk"
TOWER = "h00S"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_optional(archive, name):
    try:
        return archive.read(name)
    except KeyError:
        return None


def data(archive, kind):
    text = string_table(archive.read("war3map.wts"))
    return object_records(lambda n: read_optional(archive, n), kind, text)


def field(records, uid, name, default=None):
    cell = records[uid][1].get((name, 0, 0))
    return cell.value if cell is not None else default


def command_records(abilities):
    return {("abilities", uid): {"parent": parent, "fields": [
        (fid, rank, ptr, cell.value) for (fid, rank, ptr), cell in fields.items()
    ]} for uid, (parent, fields) in abilities.items()}


def build_profiles():
    location = json.loads(GAME_LOCATION.read_bytes())
    with game_reader(Path(location["dll"]), Path(location["game"])) as read:
        stock_func = read(r"war3.w3mod:units\commandfunc.txt")
        stock_strings = read(r"war3.w3mod:_locales\enus.w3mod:units\commandstrings.txt")
    with ZipFile(CACHE) as z:
        stock_neutral = z.read("custom_v1/units/neutralabilityfunc.txt")

    def edit(blob, section, changes):
        regex = rb"(?ms)^\[" + section.encode() + rb"\][^\n]*\n.*?(?=^\[|\Z)"
        block, = list(re.finditer(regex, blob))
        result = block[0]
        for key, value in changes.items():
            result, count = re.subn(
                rb"(?m)^(" + key.encode() + rb"=)[^\r\n]*",
                lambda m: m[1] + value.encode(), result,
            )
            assert count == 1, (section, key)
        patched = blob[:block.start()] + result + blob[block.end():]
        before, after = ini(blob), ini(patched)
        assert before.keys() == after.keys()
        assert {s for s in before if before[s] != after[s]} == {section}
        assert all(after[section][k] == v for k, v in changes.items())
        return patched

    # ANbu controls the native neutral build ability's button; CmdBuild also
    # carries the engine's position, tooltip and hotkey for the generic menu.
    # Human, Orc, Night Elf, Undead and Naga profiles are not changed.
    return {
        FUNCTION_FILE: edit(stock_func, "CmdBuild", {"Buttonpos": "1,2"}),
        STRINGS_FILE: edit(stock_strings, "CmdBuild", {
            "Hotkey": "X", "Tip": "|cffffcc00X|r Build Structure",
        }),
        NEUTRAL_FILE: edit(stock_neutral, "ANbu", {"Buttonpos": "1,2"}),
    }


def add_imports(blob):
    version, count = struct.unpack_from("<II", blob)
    assert version == 1
    cursor = 8
    physical = set()
    for _ in range(count):
        cursor += 1
        end = blob.index(0, cursor)
        physical.add(blob[cursor:end].lower())
        cursor = end + 1
    assert cursor == len(blob)
    entries = [name.encode("ascii") for name in PROFILES]
    assert not any(name.lower() in physical for name in entries)
    return struct.pack("<II", version, count + len(entries)) + blob[8:] + b"".join(
        b"\x0d" + name + b"\0" for name in entries
    )


def update_peasant_tip(blob, strings):
    obj = parse_object_data(blob)
    assert dump(obj) == blob
    worker, = [mods for table in obj[1] for header, mods in table if header[4:8] == b"h000"]
    tip, = [m for m in worker if m[0] == b"utub" and m[1] == 3]
    original = tip[2]
    assert original.endswith(b"\0")
    token = re.fullmatch(rb"TRIGSTR_(\d+)\0", original)
    text = strings[int(token[1])].encode("utf8") if token else original[:-1]
    tip[2] = text + b"|n|n|cffffcc00Z|r Blink  |  |cffffcc00X|r Build  |  |cffffcc00C|r Repair\0"
    result = dump(obj)
    tip[2] = original
    assert dump(obj) == blob
    return result


def inspect_card(solo, full):
    solo_units, full_units = data(solo, "w3u"), data(full, "w3u")
    solo_ab, full_ab = data(solo, "w3a"), data(full, "w3a")
    stock, _, _, manifest, _ = stock_data(lambda n: read_optional(solo, n))
    solo_commands = command_records(solo_ab)
    def command(uid):
        return ability_command(uid, solo_commands, stock, True).get("cast", {})
    full_command = ability_command(FROM_FULL, command_records(full_ab), stock, True)["cast"]
    assert full_command == command(FROM_FULL) == {"x": 0, "y": 2, "key": "Z"}
    assert solo_ab[FROM_FULL] == full_ab[FROM_FULL] or (
        {k: c.value for k, c in solo_ab[FROM_FULL][1].items()} ==
        {k: c.value for k, c in full_ab[FROM_FULL][1].items()}
    )
    for records in (solo_units, full_units):
        assert FROM_FULL in field(records, PEASANT, "uabi").split(",")
        assert field(records, PEASANT, "ubui") == "hhou"
        assert field(records, PEASANT, "urac") == "other"
    assert command("Ahrp") == {"x": 2, "y": 2, "key": "C"}
    # The map's neutral (Other) build command is only used by this recruitable
    # peasant among explicitly configured builders. Other races are untouched.
    authored = [uid for uid in solo_units
                if field(solo_units, uid, "urac") == "other" and field(solo_units, uid, "ubui")]
    assert sorted(authored) == [PEASANT]
    tower = {
        uid: command(uid) for uid in field(solo_units, TOWER, "uabi").split(",")
    }
    assert {uid: cmd for uid, cmd in tower.items() if "key" in cmd} == {
        "A09X": {"x": 1, "y": 2, "key": "X"},
        "Awfb": {"x": 2, "y": 1, "key": "D"},
        "A0AV": {"x": 2, "y": 2, "key": "C"},
        "AHta": {"x": 0, "y": 0, "key": "Q"},
    }, tower
    assert field(solo_units, TOWER, "uhot") == "F"
    assert field(solo_units, TOWER, "uupt") == "hwtw"
    assert field(solo_units, "hwtw", "uhot") == ""
    return {
        "full_blink": full_command, "solo_repair": command("Ahrp"),
        "build_race": "Other (native neutral command)", "peasant_builds": ["hhou"],
        "tower_commands": tower, "tower_upgrade_key": "F",
        "scout_tower_downgrade": {"classic_key": None, "default_position": [0, 2]},
        "native_data_version": manifest["versions"][0]["version"],
    }


def build():
    assert not OUTPUT.exists()
    if not BASE.exists():
        assert sha(ACTIVE / PRIOR) == sha(MAPS / "Solo Foots" / PRIOR) == PRIOR_SHA
        BASE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ACTIVE / PRIOR, BASE)
    assert sha(BASE) == PRIOR_SHA and sha(FULL) == FULL_SHA
    original_sources = checks.protected_sources()
    with Archive(CFG["stormlib"], BASE) as old, Archive(CFG["stormlib"], FULL) as full:
        report = inspect_card(old, full)
        for entry in PROFILES:
            assert read_optional(old, entry) is None
        info = old.read("war3map.w3i")
        payloads = {
            **build_profiles(),
            "war3map.j": old.read("war3map.j"),
            "war3map.w3i": info[:28] + TITLE.encode() + info[info.index(0, 28):],
            "war3map.imp": add_imports(old.read("war3map.imp")),
            "war3mapSkin.w3u": update_peasant_tip(
                old.read("war3mapSkin.w3u"), string_table(old.read("war3map.wts"))
            ),
        }
    source = HERE / "src"
    for n, blob in payloads.items():
        path = source.joinpath(*n.split("\\"))
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(blob)
    project = STAGE / "projects/solo"
    (project / "release").mkdir(parents=True, exist_ok=True)
    shutil.copytree(source, project / "src", dirs_exist_ok=True)
    shutil.copy2(BASE, project / "release" / PRIOR)
    shutil.copy2(ROOT / "tools.local.json", STAGE / "tools.local.json")
    metadata = dict(map_type="Solo Foots", release=PRIOR, sha256=PRIOR_SHA, output=NAME, source_overlay=True)
    (HERE / "project.json").write_text(json.dumps(metadata, indent=2), encoding="utf8")
    shutil.copy2(HERE / "project.json", project / "project.json")
    (STAGE / "source-before.json").write_text(json.dumps(original_sources), encoding="utf8")
    build_map.ROOT = STAGE
    build_map.build("solo", NAME)
    verify()


def verify():
    assert sha(BASE) == PRIOR_SHA and sha(FULL) == FULL_SHA
    with Archive(CFG["stormlib"], BASE) as old, Archive(CFG["stormlib"], OUTPUT) as new, \
            Archive(CFG["stormlib"], FULL) as full:
        report = inspect_card(old, full)
        assert inspect_card(new, full) == report
        assert ini(new.read(FUNCTION_FILE))["CmdBuild"]["Buttonpos"] == "1,2"
        assert ini(new.read(STRINGS_FILE))["CmdBuild"]["Hotkey"] == "X"
        assert ini(new.read(NEUTRAL_FILE))["ANbu"]["Buttonpos"] == "1,2"
        assert new.read("war3map.j") == old.read("war3map.j")
        for n in ("war3map.w3a", "war3mapSkin.w3a", "war3map.w3u"):
            assert new.read(n) == old.read(n)
        internal = {"(attributes)", "(listfile)", "(signature)"}
        for n in {*PROFILES, "war3map.j", "war3map.w3i", "war3map.imp", "war3mapSkin.w3u"} | internal:
            read_optional(old, n)
            read_optional(new, n)
        old_entries = checks.enumerate_entries(old)
        new_entries = checks.enumerate_entries(new)
        edited = [n for n in old_entries if n not in internal and old.read(n) != new.read(n)]
        assert set(edited) == {"war3map.w3i", "war3map.imp", "war3mapSkin.w3u"}, edited
        before = {n.casefold() for n in old_entries}
        after = {n.casefold() for n in new_entries}
        assert after - before == {n.casefold() for n in PROFILES}, (after - before, before - after)
        assert not before - after
    assert json.loads((STAGE / "source-before.json").read_bytes()) == checks.protected_sources()
    report.update({"output": NAME, "sha256": sha(OUTPUT), "baseline_sha256": PRIOR_SHA,
                   "blink_reference_sha256": FULL_SHA, "prior_archive_entries_checked": len(old_entries),
                   "changed_existing_payloads": edited, "added_payloads": list(PROFILES),
                   "native_build": {"key": "X", "x": 1, "y": 2},
                   "gameplay_script_unchanged": True, "verified": True})
    evidence = HERE / "evidence"
    evidence.mkdir(exist_ok=True)
    (evidence / "static-verification.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report, indent=2))


def delivery():
    evidence = HERE / "evidence"
    expected = json.loads((evidence / "static-verification.json").read_bytes())["sha256"]
    installed = []
    for directory in (ACTIVE, MAPS / "Solo Foots"):
        maps = [p for p in directory.iterdir() if p.is_file() and p.suffix.lower() in (".w3x", ".w3m")]
        assert len(maps) == 1 and maps[0].name == NAME and sha(maps[0]) == expected, directory
        installed.append(str(maps[0]))
    archives = []
    for directory in (ACTIVE / "Test Archives", MAPS / "Archive/Solo Foots"):
        copies = [p for p in directory.rglob(PRIOR) if sha(p) == PRIOR_SHA]
        assert copies, directory
        archives.append(str(copies[0]))
    report = dict(installed=installed, archived=archives, sha256=expected)
    (evidence / "delivery.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify-install"]:
        delivery()
    elif sys.argv[1:] == ["--verify"]:
        verify()
    else:
        assert not sys.argv[1:], "Use no arguments to build, --verify, or --verify-install."
        build()
