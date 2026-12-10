"""Build and verify the balance rollout against each installed map's own baseline."""

import csv
import importlib.util
import json
from pathlib import Path
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "build/troop-balance-parity"


def load_script(name, relative_path):
    spec = importlib.util.spec_from_file_location(name, HERE.parent / relative_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


cadence = load_script("cadence", "799x-troop-cadence-v7/build.py")
worker = load_script("worker", "solo-peasant-build-command/build.py")
support = cadence.support
Archive = cadence.Archive
once = cadence.once
MAPS = support.MAPS
DLL = support.CFG["stormlib"]
FAMILIES = {
    "799x": ("799X", "799X RC6 Mass Cannibalize v6", cadence.PREVIOUS_SHA,
             "799X RC6 Shared Balance v8"),
    "solo": ("Solo Foots", "Solo Foots Peasant Hotkeys v4",
             "81b8c26ecb485e920fd74526616586e9b263fc37a1464229dc52c9a4a3abf29b",
             "Solo Foots Shared Balance v5"),
    "ffa": ("FFA Foots", "FFA Foots Spell Fixes v3",
            "d2245a4d44e45614bf0d3fd2ad83864a8da83d59097466e9a294a72734d19b16",
            "FFA Foots Shared Balance v4"),
}
FUNCTION = re.compile(r"(?ms)^[ \t]*function (\w+) takes\b.*?^[ \t]*endfunction")
DATA_FILES = ("war3map.w3u", "war3mapSkin.w3u", "war3map.w3a", "war3mapSkin.w3a")
TIP_CHANGES = HERE.parent / "799x-tooltip-review/evidence/Tooltip-changes.tsv"
OPENING = (HERE / "opening.j").read_text(encoding="utf8")


def test_folder(key):
    folder = MAPS / "Tests" / FAMILIES[key][0]
    return folder / "Shared Balance" if key != "ffa" else folder


def source_path(key):
    return HERE / "maps" / key / "release" / (FAMILIES[key][1] + ".w3x")


def output_path(key):
    return STAGE / "build" / key / (FAMILIES[key][3] + ".w3x")


def assignment(text, array, value=r"-?\d+(?:\.\d+)?"):
    return re.compile(rf"(?m)^([ \t]*set {array}\[(\d+)\]\s*=\s*)({value})[ \t]*$").finditer(text)


def slots(jass):
    result = {}
    for field in ("udg_base_type", "udg_spawn_unit"):
        records = list(assignment(jass, field, r"'.{4}'"))
        result[field] = {int(m[2]): m[3][1:-1] for m in records}
        assert len(records) == len(result[field]) == 51
        assert set(result[field]) == set(range(51))
    ids = result["udg_spawn_unit"]
    assert ids[10] == ids[40] == "n04X"
    assert not {"oXKd", "o019"} & set(ids.values())
    assert set(cadence.RATES) <= set(ids.values())
    return ids, result["udg_base_type"]


def numbers(jass, array):
    matches = list(assignment(jass, array))
    numbers_by_slot = {int(m[2]): float(m[3]) for m in matches}
    assert len(matches) == len(numbers_by_slot) == 51, array
    return numbers_by_slot


def rewrite_array(body, array, update):
    original = numbers(body, array)
    rewritten = body
    for m in reversed(list(assignment(body, array))):
        slot = int(m[2])
        if slot in update and update[slot] != original[slot]:
            rewritten = rewritten[:m.start(3)] + f"{update[slot]:g}" + rewritten[m.end(3):]
    assert numbers(rewritten, array) == original | update
    return rewritten


def get_functions(jass):
    return {m[1]: m[0] for m in FUNCTION.finditer(jass)}


def other_family_jass(key, blob):
    script = blob.decode("utf-8-sig").replace("\r\n", "\n")
    functions = get_functions(script)
    units, bases = slots(script)
    attack = {i: cadence.ATTACK_INTERVAL for i, uid in units.items() if uid == "otbk"}
    rate = {i: cadence.RATES[uid] for i, uid in units.items() if uid in cadence.RATES}
    setup = functions["Trig_set_spawn_variables_Actions"]
    assert {i: numbers(setup, "udg_unit_att_CD")[i] for i in attack} == {16: 1.2, 50: 1.2}
    assert numbers(setup, "SyncTicks")[0] == 32
    assert "call TimerStart(CreateTimer(),0.50,true,function AXFood)" in functions["AXInit"]
    assert "return idx" in functions["AXSlot"]
    edits = {
        "Trig_set_spawn_variables_Actions": rewrite_array(
            rewrite_array(setup, "SyncTicks", {i: n * 4 for i, n in rate.items()}),
            "udg_unit_att_CD", attack,
        ),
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
        "AXFood": cadence.REGEN_TICK + once(
            functions["AXFood"], "    set p=null\nendfunction",
            "    call FFBerserkerRegenTick()\n    set p=null\nendfunction",
        ),
        "Trig_MASS_timer_Actions": """function Trig_MASS_timer_Actions takes nothing returns nothing
    set udg_t_premass=90.00
    call ExecuteFunc("FFBalanceBeginOpening")
    call StartTimerBJ(udg_timer_premass, false, udg_t_premass)
    call CreateTimerDialogBJ(udg_timer_premass, "TRIGSTR_1138")
    set udg_timer_window_premass=GetLastCreatedTimerDialogBJ()
    call TimerDialogDisplayBJ(true, udg_timer_window_premass)
endfunction""",
        "Trig_eight_mass_bonus_Actions": """function Trig_eight_mass_bonus_Actions takes nothing returns nothing
    call ExecuteFunc("FFBalanceBonusFootmen")
endfunction""",
    }
    mass_start = functions["Trig_Mass_START_Actions"]
    mass_start = once(mass_start, "    set udg_spawnprotection=false",
                      "    set udg_spawnprotection=false\n"
                      "    call DisableTrigger(gg_trg_keep_footy_in_base)\n"
                      '    call ExecuteFunc("FFBalanceReleaseFootmen")')
    main = functions["main"]
    edits["InitCustomTriggers"] = once(functions["InitCustomTriggers"], "    call InitTrig_Foot_Spawn()\n", "")
    if key == "solo":
        edits["FFGS_InitSettings"] = rewrite_array(
            functions["FFGS_InitSettings"], "ffgs_spawn_interval", rate)
        edits["SoloFootsSpawnTick"] = once(
            functions["SoloFootsSpawnTick"], """    if not sf_early_wave_done and udg_gametime_s >= 70 then
        set sf_early_wave_done=true
        call SoloFootsSpawnEarlyWave()
    endif
""", "").replace("        set idx=0\n", "        set idx=1\n")
        edits["Trig_keep_footy_in_base_Conditions"] = once(
            functions["Trig_keep_footy_in_base_Conditions"],
            "    // Pre-mass foot release is disabled; all footmen remain parked until mass.\n    return false",
            "    if not udg_spawnprotection then\n        return false\n    endif",
        )
        mass_start = once(mass_start, '    call ExecuteFunc("SoloFootsMassRelease")',
                          '    call ExecuteFunc("SoloFootsMassPositionHeroes")')
        center_setup = "\n".join(line for line in functions["SoloFootsMassPreload"].splitlines()
                                 if re.match(r"    set sf_mass_center_[xy]=", line))
        assert len(center_setup.splitlines()) == 2
        main = once(main, "    call SoloFootsMassPreload()",
                    center_setup)
        setup_stats = "call BalanceFFGS_ComputeStats(0, playerNumber)"
        apply_stats = ("call SoloFootsSpawnApplyStats(footman, playerNumber, 0)\n"
                       "                    call BalanceStats(footman, 0, playerNumber)")
        toggle = " and ffgs_spawn_enabled_player[51 * playerNumber]"
    else:
        edits["Trig_eight_Actions"] = once(functions["Trig_eight_Actions"], "        set udg_X_base=0",
                                          "        set udg_X_base=1")
        main = once(main, "    call SF_PreloadOpening()\n", "")
        setup_stats = "call FFGS_ComputeStats(0, playerNumber)"
        apply_stats = ("if udg_xmas[playerNumber] then\n"
                       "                        call UnitAddAbility(footman, 'A0DD')\n"
                       "                    endif\n"
                       "                    call BalanceStats(footman, 0, playerNumber)")
        toggle = ""
    edits["Trig_Mass_START_Actions"] = mass_start
    edits["main"] = OPENING.replace("$PREPARE_STATS", setup_stats).replace(
        "$APPLY_STATS", apply_stats).replace("$SPAWN_TOGGLE", toggle) + "\n" + main
    header = "    group FFBerserkerRegenUnits = null\n    group FFBalanceProtectedFootmen = null\n"
    assert script.startswith("globals\n") and "FFBerserkerRegen" not in script
    result = "globals\n" + header + script[len("globals\n"):]
    for name, body in edits.items():
        result = once(result, functions[name], body)
    assert slots(result) == (units, bases)
    assert "call InitTrig_eight_mass_bonus()" in edits["InitCustomTriggers"]
    assert "call InitTrig_keep_footy_in_base()" in edits["InitCustomTriggers"]
    if b"\r\n" in blob:
        result = result.replace("\n", "\r\n")
    return (b"\xef\xbb\xbf" if blob.startswith(b"\xef\xbb\xbf") else b"") + result.encode("utf8")


def schedule(key, script):
    units, bases = slots(script)
    functions = get_functions(script)
    setup = functions["Trig_set_spawn_variables_Actions"]
    if key == "799x":
        seconds = numbers(functions["FFGS_InitSettings"], "ffgs_spawn_interval")
    else:
        seconds = {i: ticks / 4 for i, ticks in numbers(setup, "SyncTicks").items()}
    attacks = numbers(setup, "udg_unit_att_CD")
    return [{"slot": i, "unit": units[i], "base": bases[i], "seconds": seconds[i],
             "attack_interval": attacks[i]} for i in range(51)]


def objects(blob, name):
    return support.editor.Objects(blob, name.endswith(".w3a"))


def command_payloads(base, solo):
    changes = {}
    for name in worker.PROFILES:
        profile = solo.read(name)
        existing = support.optional(base, name)
        if existing is None:
            changes[name] = profile
        else:
            assert existing == profile, name
    if changes:
        assert set(changes) == set(worker.PROFILES)
        changes["war3map.imp"] = worker.add_imports(base.read("war3map.imp"))
    return changes


def port_tips(base, donor, decoded_abilities, tables):
    skills = tables["war3mapSkin.w3a"]
    texts = support.string_table(base.read("war3map.wts"))
    donor_skills = support.merged(donor, "w3a")
    replacements = []
    with TIP_CHANGES.open(encoding="utf-8-sig", newline="") as stream:
        for row in csv.DictReader(stream, delimiter="\t"):
            name = row["Payload"]
            uid = row["Object"]
            field = row["Field"]
            rank = int(row["Rank"])
            if not name.endswith(".w3a"):
                continue
            # The learn/cast claims transfer only when gameplay fields agree.
            own, reference = decoded_abilities[uid], donor_skills[uid]
            relevant = {
                "A00L": {"Uhf1", "Uhf2", "adur", "acdn", "amcs"},
                "A0GM": {"Hfa1", "amcs", "alev", "aran"},
                "A0BZ": {"Sds1"},
                "A0CT": {"Ocr1", "Ocr2", "Ocr3", "Ocr4", "alev"},
                "A0DG": {"Efk1", "Efk2", "aare", "amcs", "acdn", "alev"},
                "AREW": {"amcs"},
            }[uid]
            def fields(record):
                return {k: cell.value for k, cell in record[1].items() if k[0] in relevant}
            if own[0] != reference[0] or fields(own) != fields(reference):
                if uid != "AREW":
                    continue
                stored_mana = own[1].get(("amcs", rank, 0))
                if stored_mana is None or tables[name].find(uid, field, rank) is None:
                    continue
                literal = tables[name].string(uid, field, rank)
                m = re.fullmatch(r"TRIGSTR_(\d+)", literal)
                old = texts[int(m[1])] if m else literal
                text = re.sub(r"(?i)(Mana(?: cost)?[ \t]*:[ \t]*)\d+(?:\.\d+)?",
                              lambda match: match[1] + str(stored_mana.value), old)
            else:
                text = row["After"]
            target = tables[name]
            if uid not in target.idx:
                target = skills if uid in skills.idx else tables["war3map.w3a"]
            target.set(uid, field, rank, 3, text)
            replacements.append((uid, field, rank))
    return replacements


def plan(key, base, donor, solo):
    is_full = key == "799x"
    title = FAMILIES[key][3]
    source = donor if is_full else base
    raw = source.read("war3map.j")
    body = raw if is_full else other_family_jass(key, raw)
    production = schedule(key, body.decode("utf-8-sig").replace("\r\n", "\n"))
    tables = {name: objects(source.read(name), name) for name in DATA_FILES}
    units = tables["war3map.w3u"]
    skin = tables["war3mapSkin.w3u"]
    original_units = support.merged(source, "w3u")
    spell_tip = "|n|n|cffffcc00C|r Cannibalize: consume a nearby corpse to heal up to 1,200 HP over 25 seconds (120s cooldown)."
    spell_edits = []
    if not is_full:
        support.choose_slot(base)
        donor_strings = support.string_table(donor.read("war3map.wts"))
        donor_units = support.merged(donor, "w3u")
        for name in ("war3map.w3a", "war3mapSkin.w3a"):
            target = tables[name]
            record = objects(donor.read(name), name).idx["AcAb"]
            assert "AcAb" not in target.idx and record[0][:8] == b"AcanAcAb"
            for mod in record[1]:
                match = re.fullmatch(rb"TRIGSTR_(\d+)\0", mod[2][8:]) if mod[1] == 3 else None
                if match:
                    mod[2] = mod[2][:8] + donor_strings[int(match[1])].encode("utf8") + b"\0"
            target.groups[1].append(record)
            target.idx["AcAb"] = record
        for uid in ("uabo", "u009"):
            ability_list = units.string(uid, "uabi")
            units.set(uid, "uabi", 0, 3, ability_list + ",AcAb")
            skin.set(uid, "utub", 0, 3, support.cell(donor_units, uid, "utub"))
        units.set("otbk", "ua1c", 0, 2, cadence.ATTACK_INTERVAL)
        units.set("nskf", "umpr", 0, 2, 1.0)
        for uid in ("nskf", "otbk"):
            skin.set(uid, "utub", 0, 3, support.cell(donor_units, uid, "utub"))
        spell_edits = port_tips(base, donor, support.merged(base, "w3a"), tables)
        skills = tables["war3mapSkin.w3a"]
        donor_skills = support.merged(donor, "w3a")
        for field in ("atp1", "aub1"):
            skills.set("A0HG", field, 1, 3, support.cell(donor_skills, "A0HG", field, 1))
        for slot in production:
            uid, building = slot["unit"], slot["base"]
            tip = support.cell(original_units, building, "utub")
            tip, found = re.subn(r"(?i)(Spawn interval\|r )[\d.]+s",
                                 lambda m: m[1] + f"{slot['seconds']:g}s", tip)
            assert found == 1, (building, tip)
            tip = re.sub(r"(Attack (?:cooldown|interval) )[\d.]+s",
                         lambda m: m[1] + f"{slot['attack_interval']:g}s", tip)
            if uid == "hfoo":
                tip += "|nTwo per regular batch before Mass; one from Mass start. Bonus batches are separate."
            elif uid == "nskf":
                tip += "|n150 starting/max mana; regenerates 1 mana/sec. Burning Arrows costs 7 mana per shot."
            elif uid == "otbk":
                tip += "|nTroll Regeneration: +0.5 HP/sec bonus."
            elif uid in ("uabo", "u009"):
                tip = tip.replace("Cannabilize", "Cannibalize")
                if uid == "u009":
                    tip = tip.replace("Spawned unit|r Abomination", "Spawned unit|r Dark Abomination")
                tip += spell_tip
            skin.set(building, "utub", 0, 3, tip)
    channels = command_payloads(base, solo)
    if channels:
        skin.set("h000", "utub", 0, 3, support.cell(support.merged(solo, "w3u"), "h000", "utub"))
    info = source.read("war3map.w3i")
    updates = {name: obj.encode() for name, obj in tables.items()}
    updates.update(channels)
    updates.update({"war3map.j": body,
                    "war3map.w3i": info[:28] + title.encode() + info[info.index(0, 28):]})
    return {n: b for n, b in updates.items() if b != support.optional(base, n)}, production, spell_edits


def keep_baselines():
    for key, (family, predecessor, sha, _) in FAMILIES.items():
        path = source_path(key)
        if not path.exists():
            active = test_folder(key) / path.name
            assert support.sha(active) == support.sha(MAPS / family / path.name) == sha
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(active, path)
        assert support.sha(path) == sha


def verify_worker(base, built, units, abilities):
    stock, _, _, _, _ = support.stock_data(lambda n: support.optional(built, n))
    command_records = worker.command_records(abilities)
    for uid, expected in (("AIbk", {"x": 0, "y": 2, "key": "Z"}),
                          ("Ahrp", {"x": 2, "y": 2, "key": "C"})):
        assert support.ability_command(uid, command_records, stock, True)["cast"] == expected
    assert support.cell(units, "h000", "uabi") == "AIbk,ACmi,Ahrp"
    assert support.cell(units, "h000", "urac") == "other"
    assert support.cell(units, "h000", "ubui") == "hhou"
    assert worker.ini(built.read(worker.FUNCTION_FILE))["CmdBuild"]["Buttonpos"] == "1,2"
    assert worker.ini(built.read(worker.STRINGS_FILE))["CmdBuild"]["Hotkey"] == "X"
    assert worker.ini(built.read(worker.NEUTRAL_FILE))["ANbu"]["Buttonpos"] == "1,2"
    old_units = support.merged(base, "w3u")
    assert support.cell(units, "h00S", "uabi") == support.cell(old_units, "h00S", "uabi")


def verified_output(key, base, payloads, production, spell_edits):
    output = output_path(key)
    with Archive(DLL, output) as built:
        for name, blob in payloads.items():
            assert built.read(name) == blob, name
        script = built.read("war3map.j").decode("utf-8-sig").replace("\r\n", "\n")
        assert production == schedule(key, script)
        assert all(r["seconds"] == cadence.RATES[r["unit"]] for r in production if r["unit"] in cadence.RATES)
        assert all(r["attack_interval"] == 1.15 for r in production if r["unit"] == "otbk")
        units, abilities = support.merged(built, "w3u"), support.merged(built, "w3a")
        for uid in ("uabo", "u009"):
            assert "AcAb" in support.cell(units, uid, "uabi").split(",")
        for fid, rank, pointer, expected in (
            ("acdn", 1, 0, 120.0), ("adur", 1, 0, 25.0),
            ("Can1", 1, 1, 48.0), ("Can2", 1, 2, 1200.0),
            ("ahky", 0, 0, "C"), ("abpx", 0, 0, 2), ("abpy", 0, 0, 2),
        ):
            assert support.cell(abilities, "AcAb", fid, rank, pointer) == expected
        assert support.cell(units, "nskf", "umpr") == 1.0
        assert support.cell(units, "nskf", "umpi") == support.cell(units, "nskf", "umpm") == 150
        assert "A0HG" in support.cell(units, "otbk", "uabi").split(",")
        assert abs(support.cell(units, "otbk", "ua1c") - 1.15) < 0.00001
        assert "0.5 HP" in support.cell(abilities, "A0HG", "aub1", 1)
        assert "C|r Repair" in support.cell(units, "h000", "utub")
        verify_worker(base, built, units, abilities)
        for r in production:
            tip = support.cell(units, r["base"], "utub")
            assert f"Spawn interval|r {r['seconds']:g}s" in tip, (key, r, tip)
        bookkeeping = {"(attributes)", "(listfile)", "(signature)"}
        for archive in (base, built):
            for name in set(payloads) | bookkeeping | {r"Splats\LightningData.slk"}:
                support.optional(archive, name)
        names = support.checks.enumerate_entries(base)
        new_names = support.checks.enumerate_entries(built)
        named_new = {n for n in payloads if support.optional(base, n) is None}
        observed = {n.casefold() for n in new_names}
        expected = {n.casefold() for n in names + list(named_new)}
        assert observed == expected, (observed - expected, expected - observed)
        changed = {n.casefold() for n in names if n not in bookkeeping and base.read(n) != built.read(n)}
        assert changed | {n.casefold() for n in named_new} == {n.casefold() for n in payloads}
    report = dict(output=output.name, sha256=support.sha(output), archive_entries_checked=len(names),
                  previous_sha256=FAMILIES[key][2], changed_entries=sorted(payloads),
                  production_slots=production, updated_spell_tips=spell_edits, live_game_test=False)
    evidence = HERE / "maps" / key / "verification.json"
    evidence.write_text(json.dumps(report, indent=2), encoding="utf8")
    print(f"{key}: {len(production)} slots, {len(names)} original payloads, SHA256 {report['sha256']}")


def build(key):
    feature = HERE / "maps" / key
    project = STAGE / "projects" / key
    donor_path = cadence.OUTPUT
    if not donor_path.exists():
        cadence.build()
    assert support.sha(donor_path) == json.loads((cadence.EVIDENCE / "verification.json").read_bytes())["sha256"]
    with Archive(DLL, source_path(key)) as base, Archive(DLL, donor_path) as donor, Archive(DLL, source_path("solo")) as solo:
        payloads, production, spell_edits = plan(key, base, donor, solo)
        for home in (feature, project):
            src = home / "src"
            src.mkdir(parents=True, exist_ok=True)
            for filename, blob in payloads.items():
                path = src / filename
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(blob)
            meta = dict(map_type=FAMILIES[key][0], release=source_path(key).name,
                        sha256=FAMILIES[key][2], output=output_path(key).name, source_overlay=True)
            (home / "project.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
        (project / "release").mkdir(exist_ok=True)
        shutil.copy2(source_path(key), project / "release" / source_path(key).name)
        shutil.copy2(ROOT / "tools.local.json", STAGE / "tools.local.json")
        support.build_map.ROOT = STAGE
        if not output_path(key).exists():
            support.build_map.build(key, output_path(key).name)
        verified_output(key, base, payloads, production, spell_edits)


def verify_install():
    deliveries = {}
    for key, (family, _, previous_sha, _) in FAMILIES.items():
        report = json.loads((HERE / "maps" / key / "verification.json").read_bytes())
        tests, main = test_folder(key), MAPS / family
        recorded = []
        for folder in (tests, main):
            maps = [p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in (".w3x", ".w3m")]
            assert len(maps) == 1 and maps[0].name == report["output"]
            assert support.sha(maps[0]) == report["sha256"]
            recorded.append(str(maps[0]))
        archived = []
        for folder in (tests / "Test Archives", MAPS / "Archive" / family):
            prior = next(p for p in folder.rglob(source_path(key).name) if support.sha(p) == previous_sha)
            archived.append(str(prior))
        deliveries[key] = dict(installed=recorded, archived=archived, sha256=report["sha256"])
    (HERE / "delivery.json").write_text(json.dumps(deliveries, indent=2), encoding="utf8")
    print(json.dumps(deliveries, indent=2))


if __name__ == "__main__":
    if sys.argv[1:] == ["--verify-install"]:
        verify_install()
    else:
        keep_baselines()
        for family in sys.argv[1:] or FAMILIES:
            build(family)
