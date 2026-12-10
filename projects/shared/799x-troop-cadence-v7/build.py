"""Apply 799X troop cadence and the Berserker Troll Regeneration bonus."""

import importlib.util
import json
from pathlib import Path
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "build/799x-troop-cadence-v7"
PREVIOUS = "799X RC6 Mass Cannibalize v6.w3x"
PREVIOUS_SHA = "c63011be99b1c2f3c10cad00aded175db677dbcd613cf8d076f43899b535afab"
TITLE = "799X RC6 Mass Troop Cadence v7"
NAME = TITLE + ".w3x"
BASE = HERE / "release" / PREVIOUS
OUTPUT = STAGE / "build/799x" / NAME
EVIDENCE = HERE / "evidence"

spec = importlib.util.spec_from_file_location("mass_support", HERE.parent / "799x-abomination-cannibalize/build.py")
support = importlib.util.module_from_spec(spec)
spec.loader.exec_module(support)
from map_archive import Archive

RATE_GROUPS = {
    6.25: ("e00H", "otbk", "hmil", "uskm", "hspt", "uban", "earc"),
    7.0: ("hrif", "esen", "ohun", "n04X", "orai"),
    7.5: ("hkni", "e00I", "uabo", "hdhw"),
    # Dark Knight appears twice in the request; the later dark-unit group wins.
    8.0: ("e004", "h014", "h018", "u009", "otau"),
    8.5: ("o009",),
}
RATES = {uid: rate for rate, uids in RATE_GROUPS.items() for uid in uids}
assert len(RATES) == sum(map(len, RATE_GROUPS.values())) == 22
ATTACK_INTERVAL = 1.15
BONUS_PER_SECOND = 0.5
TICK_SECONDS = 0.5
TROLL_REGEN = "A0HG"

FN = re.compile(r"(?ms)^function (\w+) takes\b.*?^[ \t]*endfunction")
SLOTS = re.compile(r"(?m)^set udg_(spawn_unit|base_type)\[(\d+)\]='(.{4})'")
CADENCE = re.compile(r"(?m)^(\s*set ffgs_spawn_interval\[(\d+)\]=)([\d.]+)")
ATTACK = re.compile(r"(?m)^(set udg_unit_att_CD\[(\d+)\]=)([\d.]+)")
REGEN_TICK = f"""function FFBerserkerRegenTick takes nothing returns nothing
    local integer index = BlzGroupGetSize(FFBerserkerRegenUnits) - 1
    local unit u
    local real life
    local real maximum
    loop
        exitwhen index < 0
        set u = BlzGroupUnitAt(FFBerserkerRegenUnits, index)
        if GetUnitTypeId(u) == 0 then
            call GroupRemoveUnit(FFBerserkerRegenUnits, u)
        elseif GetUnitTypeId(u) == 'otbk' and GetUnitAbilityLevel(u, '{TROLL_REGEN}') > 0 then
            set life = GetWidgetLife(u)
            set maximum = GetUnitState(u, UNIT_STATE_MAX_LIFE)
            if life > 0.405 and life < maximum then
                call SetWidgetLife(u, RMinBJ(life + {BONUS_PER_SECOND * TICK_SECONDS:.2f}, maximum))
            endif
        endif
        set index = index - 1
    endloop
    set u = null
endfunction

"""


def once(text, old, new):
    assert text.count(old) == 1, old[:100]
    return text.replace(old, new)


def script_plan(raw):
    crlf = b"\r\n" in raw
    jass = raw.decode("utf8").replace("\r\n", "\n")
    functions = {m[1]: m[0] for m in FN.finditer(jass)}
    slots = {"spawn_unit": {}, "base_type": {}}
    for field, index, uid in SLOTS.findall(jass):
        slots[field][int(index)] = uid
    assert set(slots["spawn_unit"]) == set(slots["base_type"]) == set(range(51))
    assert len(set(slots["base_type"].values())) == 51
    assert {slots["spawn_unit"][i] for i in (10, 40)} == {"n04X"}
    assert not {"oXKd", "o019"} & set(slots["spawn_unit"].values())
    intervals = {int(i): float(s) for _, i, s in CADENCE.findall(functions["FFGS_InitSettings"])}
    assert set(intervals) == set(range(51))
    attacks = {int(i): float(s) for _, i, s in ATTACK.findall(functions["Trig_set_spawn_variables_Actions"])}
    assert set(attacks) == set(range(51))
    berserkers = {i for i, uid in slots["spawn_unit"].items() if uid == "otbk"}
    assert berserkers == {16, 50} and all(attacks[i] == 1.2 for i in berserkers)
    assert set(RATES).issubset(slots["spawn_unit"].values())
    target = {i: RATES.get(uid, intervals[i]) for i, uid in slots["spawn_unit"].items()}
    assert all((rate / 0.25).is_integer() for rate in target.values())

    def rate_line(m):
        i = int(m[2])
        return m[1] + f"{target[i]:g}" if target[i] != intervals[i] else m[0]

    replacements = {
        "FFGS_InitSettings": CADENCE.sub(rate_line, functions["FFGS_InitSettings"]),
        "Trig_set_spawn_variables_Actions": ATTACK.sub(
            lambda m: m[1] + f"{ATTACK_INTERVAL:g}" if int(m[2]) in berserkers else m[0],
            functions["Trig_set_spawn_variables_Actions"],
        ),
        # Use the existing unit indexer so newly created Berserkers are covered
        # independently of spawn slot or later ownership changes.
        "InitializeUnitIndexer": once(
            functions["InitializeUnitIndexer"], "    set udg_UnitIndexerEnabled=true",
            "    set FFBerserkerRegenUnits=CreateGroup()\n    set udg_UnitIndexerEnabled=true",
        ),
        "IndexUnit": once(
            functions["IndexUnit"], "        call SetUnitUserData(udg_UDexUnits[udg_UDex], udg_UDex)",
            "        call SetUnitUserData(udg_UDexUnits[udg_UDex], udg_UDex)\n"
            "        if GetUnitTypeId(GetFilterUnit()) == 'otbk' and not IsUnitIllusion(GetFilterUnit()) then\n"
            "            call GroupAddUnit(FFBerserkerRegenUnits, GetFilterUnit())\n"
            "        endif",
        ),
        "AXFood": REGEN_TICK + once(
            functions["AXFood"], "    set p=null\nendfunction",
            "    call FFBerserkerRegenTick()\n    set p=null\nendfunction",
        ),
    }
    assert "call TimerStart(CreateTimer(),0.50,true,function AXFood)" in functions["AXInit"]
    assert "FFBerserkerRegen" not in jass
    assert jass.startswith("globals\n")
    changed = "globals\n    group FFBerserkerRegenUnits = null\n" + jass[len("globals\n"):]
    for name, new in replacements.items():
        changed = once(changed, functions[name], new)
    final = {m[1]: m[0] for m in FN.finditer(changed)}
    assert {n for n in final if final[n] != functions.get(n)} == {*replacements, "FFBerserkerRegenTick"}
    assert {int(i): float(s) for _, i, s in CADENCE.findall(final["FFGS_InitSettings"])} == target
    expected_attacks = {i: ATTACK_INTERVAL if i in berserkers else v for i,v in attacks.items()}
    assert {int(i): float(s) for _, i, s in ATTACK.findall(final["Trig_set_spawn_variables_Actions"])} == expected_attacks
    assert SLOTS.findall(changed) == SLOTS.findall(jass)
    report = [{
        "slot": i, "unit": slots["spawn_unit"][i], "base": slots["base_type"][i],
        "previous_seconds": intervals[i], "seconds": target[i],
        "previous_attack_interval": attacks[i], "attack_interval": expected_attacks[i],
    } for i in range(51)]
    return (changed.replace("\n", "\r\n") if crlf else changed).encode("utf8"), report


def edit_objects(archive, slots):
    def objects(name, extended=False):
        return support.editor.Objects(archive.read(name), extended)

    units = objects("war3map.w3u")
    old_cd = units.find("otbk", "ua1c", 0)
    assert old_cd is not None and old_cd[1] in (1, 2)
    units.set("otbk", "ua1c", 0, 2, ATTACK_INTERVAL)
    skin = objects("war3mapSkin.w3u")
    strings = support.string_table(archive.read("war3map.wts"))

    def text(obj, uid, field, rank=0):
        tip = obj.string(uid, field, rank)
        match = re.fullmatch(r"TRIGSTR_(\d+)", tip)
        return strings[int(match[1])] if match else tip

    edits = []
    for r in slots:
        rate_changed = r["previous_seconds"] != r["seconds"]
        cd_changed = r["previous_attack_interval"] != r["attack_interval"]
        if not rate_changed and not cd_changed:
            continue
        uid = r["base"]
        tip = text(skin, uid, "utub")
        if rate_changed:
            tip = once(tip, f"Spawn interval|r {r['previous_seconds']:g}s", f"Spawn interval|r {r['seconds']:g}s")
        if cd_changed:
            assert r["unit"] == "otbk"
            tip = once(tip, f"Attack interval {r['previous_attack_interval']:g}s", f"Attack interval {r['attack_interval']:g}s")
            tip += "|nTroll Regeneration: +0.5 HP/sec bonus."
        skin.set(uid, "utub", 0, 3, tip)
        edits.append(uid)
    assert len(edits) == len(set(edits))
    tip = text(skin, "otbk", "utub")
    assert "Troll Regeneration" not in tip
    skin.set("otbk", "utub", 0, 3, tip.rstrip() + "|n|nTroll Regeneration gains a +0.5 HP/sec passive bonus.")

    abilities = objects("war3mapSkin.w3a", True)
    assert "additional 2" in text(abilities, TROLL_REGEN, "atp1", 1)
    abilities.set(TROLL_REGEN, "atp1", 1, 3, "Troll Regeneration")
    abilities.set(TROLL_REGEN, "aub1", 1, 3, "This Berserker's passive health regeneration includes an extra 0.5 HP per second.")
    return {"war3map.w3u": units.encode(), "war3mapSkin.w3u": skin.encode(), "war3mapSkin.w3a": abilities.encode()}, edits


def payload_plan(archive):
    jass, slots = script_plan(archive.read("war3map.j"))
    objects, tips = edit_objects(archive, slots)
    info = archive.read("war3map.w3i")
    objects["war3map.j"] = jass
    objects["war3map.w3i"] = info[:28] + TITLE.encode() + info[info.index(0, 28):]
    return objects, slots, tips


def build():
    assert not OUTPUT.exists()
    if not BASE.exists():
        active = support.ACTIVE / PREVIOUS
        assert support.sha(active) == support.sha(support.MAPS / "799X" / PREVIOUS) == PREVIOUS_SHA
        BASE.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(active, BASE)
    assert support.sha(BASE) == PREVIOUS_SHA
    with Archive(support.CFG["stormlib"], BASE) as archive:
        payloads, _, _ = payload_plan(archive)
    source = HERE / "src"
    source.mkdir(exist_ok=True)
    for name, blob in payloads.items():
        (source / name).write_bytes(blob)
    project = STAGE / "projects/799x"
    (project / "release").mkdir(parents=True, exist_ok=True)
    shutil.copy2(BASE, project / "release" / PREVIOUS)
    shutil.copytree(source, project / "src", dirs_exist_ok=True)
    shutil.copy2(ROOT / "tools.local.json", STAGE / "tools.local.json")
    meta = dict(map_type="799X", release=PREVIOUS, sha256=PREVIOUS_SHA, output=NAME, source_overlay=True)
    (HERE / "project.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
    shutil.copy2(HERE / "project.json", project / "project.json")
    support.build_map.ROOT = STAGE
    support.build_map.build("799x", NAME)
    verify()


def verify():
    assert support.sha(BASE) == PREVIOUS_SHA
    with Archive(support.CFG["stormlib"], BASE) as old, Archive(support.CFG["stormlib"], OUTPUT) as new:
        payloads, slots, tips = payload_plan(old)
        for name, blob in payloads.items():
            assert new.read(name) == blob
        units = support.merged(new, "w3u")
        assert abs(support.cell(units, "otbk", "ua1c") - ATTACK_INTERVAL) < 0.00001
        assert TROLL_REGEN in support.cell(units, "otbk", "uabi").split(",")
        abilities = support.merged(new, "w3a")
        assert "+0.5" in support.cell(units, "otbk", "utub")
        assert "0.5 HP" in support.cell(abilities, TROLL_REGEN, "aub1", 1)
        assert support.cell(abilities, "AcAb", "acdn", 1) == 120.0
        assert new.read("war3map.w3a") == old.read("war3map.w3a")
        bookkeeping = {"(attributes)", "(listfile)", "(signature)"}
        for name in set(payloads) | bookkeeping | {"war3map.wts", "war3map.w3a"}:
            support.optional(old, name)
            support.optional(new, name)
        old_entries = support.checks.enumerate_entries(old)
        new_entries = support.checks.enumerate_entries(new)
        assert {n.casefold() for n in old_entries} == {n.casefold() for n in new_entries}
        changed = [n for n in old_entries if n not in bookkeeping and old.read(n) != new.read(n)]
        assert {n.casefold() for n in changed} == {n.casefold() for n in payloads}
    result = {
        "output": NAME, "sha256": support.sha(OUTPUT), "predecessor_sha256": PREVIOUS_SHA,
        "production_slots_checked": len(slots),
        "spawn_intervals_changed": sum(r["seconds"] != r["previous_seconds"] for r in slots),
        "production_tooltips_changed": tips, "berserker_attack_interval_seconds": ATTACK_INTERVAL,
        "berserker_bonus_regen_hp_per_second": BONUS_PER_SECOND, "passive_ability": TROLL_REGEN,
        "berserker_bonus_hp_each_half_second": BONUS_PER_SECOND * TICK_SECONDS,
        "archive_entries_checked": len(old_entries), "changed_payloads": changed,
        "slots": slots, "live_game_test": False,
    }
    EVIDENCE.mkdir(exist_ok=True)
    (EVIDENCE / "verification.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps({k:v for k,v in result.items() if k!="slots"}, indent=2))


def delivery():
    expected = json.loads((EVIDENCE / "verification.json").read_bytes())["sha256"]
    installed, archived = [], []
    for folder in (support.ACTIVE, support.MAPS / "799X"):
        active = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in (".w3x", ".w3m")]
        assert len(active) == 1 and active[0].name == NAME and support.sha(active[0]) == expected
        installed.append(str(active[0]))
    for folder in (support.ACTIVE / "Test Archives", support.MAPS / "Archive/799X"):
        matches = [p for p in folder.rglob(PREVIOUS) if support.sha(p) == PREVIOUS_SHA]
        assert matches
        archived.append(str(matches[0]))
    result = dict(installed=installed, archived=archived, sha256=expected)
    (EVIDENCE / "delivery.json").write_text(json.dumps(result, indent=2), encoding="utf8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify"]:
        verify()
    elif sys.argv[1:] == ["--verify-install"]:
        delivery()
    else:
        assert not sys.argv[1:], "Use no arguments to build, --verify, or --verify-install."
        build()
