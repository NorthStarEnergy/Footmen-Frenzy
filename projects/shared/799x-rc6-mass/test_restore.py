"""Source-contract, emitted-guard and timing-model tests; not a WC3 playtest."""
import collections
import itertools
import json
import re
import unittest
from pathlib import Path
import restore as r

W = r.functions(r.donor_reference())
J = (r.HERE / "src/war3map.j").read_text(encoding="utf8")
X = r.functions(J)


def translate_guards(ff, env):
    """Execute actual simple JASS boolean guards with explicit native stubs."""
    for name, source in ff.items():
        if "takes nothing returns boolean" not in source:
            continue
        lines = [f"def {name}():"]
        depth = 1
        for line in source.splitlines()[1:-1]:
            s = line.split("//", 1)[0].strip()
            if not s:
                continue
            s = re.sub(r"\btrue\b", "True", s)
            s = re.sub(r"\bfalse\b", "False", s)
            if s == "endif":
                depth -= 1
            elif s == "else":
                depth -= 1
                lines.append("    " * depth + "else:")
                depth += 1
            elif s.startswith("if ") and s.endswith(" then"):
                lines.append("    " * depth + s[:-5] + ":")
                depth += 1
            elif s.startswith("return "):
                lines.append("    " * depth + s)
            else:
                raise AssertionError((name, s))
        exec(compile("\n".join(lines), "<emitted-jass-guard>", "exec"), env)


def guard_env(production=True, alive=True, base="hbar", count=0, maximum=60, **flags):
    env = dict(
        udg_X_playernumber=1, udg_X_base=0,
        udg_unit_production={1: production}, udg_base={1: {"type": base, "alive": alive}},
        udg_base_type={0: "hbar"}, udg_spawn_unit={0: "hfoo"}, udg_maxunitnumber=maximum,
        IsUnitAliveBJ=lambda u: u["alive"], GetUnitTypeId=lambda u: u["type"],
        ConvertedPlayer=lambda pn: pn, CountLivingPlayerUnitsOfTypeId=lambda uid, pn: count,
        GetPlayerTechCountSimple=lambda *args: 0, udg_xmas={1: False},
        udg_spawnprotection=True, udg_autosend={1: True}, udg_mass_active=False,
        udg_mode_no_mass=False, udg_Footmen_Is_Level_2=False, udg_mode_overdrive=False,
    )
    env.update(flags)
    return env


def source_settings(ff):
    pre = float(re.search(r"set udg_t_premass=([\d.]+)", ff["Trig_MASS_timer_Actions"])[1])
    lead = float(re.search(r"udg_t_premass - ([\d.]+)", ff["Trig_MASS_timer_Actions"])[1])
    mass = re.search(r"set udg_t_mass=\( \( ([\d.]+) \* ([\d.]+) \) \* ([\d.]+) \)", ff["Trig_Mass_START_Actions"])
    duration = float(mass[1]) * float(mass[2]) * float(mass[3])
    bonus = ff["Trig_MASS_PRE_START_BONUS_Actions"]
    batches = {int(i): int(v) for i, v in re.findall(r"set udg_Mass_Bonus_Spawns\[(\d+)\]=(\d+)", bonus)}
    interval = float(re.search(r"udg_spawnMassTimer, true, ([\d.]+)", bonus)[1])
    return pre, lead, duration, batches, interval


def timeline(period, settings, game_start):
    """No casualties/upgrades; isolate the timing contract from WC3 navigation."""
    pre, lead, duration, batches, bonus_interval = settings
    start = game_start + pre
    end = start + duration
    events = [(start, "mass_start", 0), (end, "mass_end", 0)]
    n = 1
    while n * period <= end + 8:
        t = n * period
        events.append((t, "regular", 2 if t < start else 1))
        n += 1
    for i in range(1, 9):
        if batches[i] == 0:
            break
        events.append((game_start + pre - lead + (i - 1) * bonus_interval, "bonus", batches[i]))
    return sorted(events)


class RestoreTests(unittest.TestCase):
    def test_only_intended_functions_and_metadata_changed(self):
        with r.Archive(r.CFG["stormlib"], r.BASELINE) as a:
            prior = r.normalized(a.read("war3map.j"))
        expected, evidence = r.patch_script(prior, r.donor_reference())
        self.assertEqual(expected, J)
        self.assertEqual(evidence["changed_functions"],
                         ["F35_MassEnabled", "FFGS_ProcessIndex", "Trig_eight_Actions"])

    def test_exact_w_footman_action_except_bookkeeping(self):
        actual = X["Trig_eight_Actions"].replace(
            "\n                    call GroupAddUnit(AXArmy[udg_X_playernumber], udg_spawned_unit[udg_X])", ""
        )
        self.assertEqual(r.tokens(actual), r.tokens(r.footman_branch(W["Trig_eight_Actions"])))

    def test_stats_and_unit_type_slot_zero_match_w(self):
        pattern = r"set (udg_(?:unit_\w+|spawn_unit|base_type)\[0\])=([^\r\n]+)"
        before = dict(re.findall(pattern, W["Trig_set_spawn_variables_Actions"]))
        after = dict(re.findall(pattern, X["Trig_set_spawn_variables_Actions"]))
        self.assertGreater(len(before), 10)
        self.assertEqual(before, after)
        self.assertEqual(after["udg_spawn_unit[0]"], "'hfoo'")

    def test_regular_route_bypasses_new_total_cap_and_staging(self):
        process = X["FFGS_ProcessIndex"]
        route = 'if idx == 0 then\n        call ExecuteFunc("Trig_eight_Actions")\n        return\n    endif'
        self.assertIn(route, process)
        self.assertLess(process.index(route), process.index("FFGS_PlayerEligible("))
        self.assertIn("return false", X["F35_MassEnabled"])
        active = X["Trig_eight_Actions"] + X["Trig_eight_mass_bonus_Actions"]
        for forbidden in ("F35_StageFootman", "F35_Wall", "FFR7_ApplyMassSpeed",
                          "FFGS_SpawnForPlayer", "ShowUnit", "PauseUnit"):
            self.assertNotIn(forbidden, active)
        self.assertIn("GetUnitLoc(udg_base[udg_X_playernumber])", active)

    def test_single_regular_timer_path(self):
        self.assertIn("set ffgs_spawn_interval[0]=8.00", X["FFGS_InitSettings"])
        self.assertIn("set ffgs_tick_seconds=0.25", X["FFGS_InitSettings"])
        self.assertIn("set ffgs_spawn_enabled[0]=true", X["FFGS_InitSettings"])
        self.assertIn("set ffgs_spawn_unlocked[0]=true", X["FFGS_InitSettings"])
        self.assertIn("DisableTrigger(gg_trg_eight)", X["FFGS_SchedulerStart"])
        self.assertIn("DisableTrigger(gg_trg_eight_start_timer)", X["FFGS_SchedulerStart"])
        self.assertIn("PauseTimer(udg_spawnTimer)", X["FFGS_SchedulerStart"])
        # W's action restarts its timer too, but that GUI trigger stays disabled.
        self.assertNotIn("EnableTrigger(gg_trg_eight)", J)
        self.assertEqual(8 / .25, 32)

    def test_original_caps_and_production_gates_executed(self):
        name = "Trig_eight_Func001Func001Func001C"
        count = 0
        for production, alive, base, living, maximum in itertools.product(
            (False, True), (False, True), ("hbar", "other"),
            (0, 59, 60, 61, 62), (0, 60),
        ):
            expected = production and alive and base == "hbar" and living <= maximum
            for ff in (W, X):
                env = guard_env(production, alive, base, living, maximum)
                translate_guards({name: ff[name]}, env)
                self.assertEqual(env[name](), expected)
            count += 1
        self.assertEqual(count, 80)
        # W allows the complete two-unit batch at the threshold (60 -> 62).
        env = guard_env(count=60)
        translate_guards({name: X[name]}, env)
        self.assertTrue(env[name]())

    def test_emitted_protection_autosend_and_level_guards(self):
        names = [
            "Trig_eight_Func001Func001Func001Func021Func021C",
            "Trig_eight_Func001Func001Func001Func021Func023C",
            "Trig_eight_Func001Func001Func001Func021Func025C",
            "Trig_eight_Func001Func001Func001Func021Func026C",
        ]
        for protection, mass, send, no_mass, level_two, od in itertools.product((False, True), repeat=6):
            flags = dict(udg_spawnprotection=protection, udg_mass_active=mass,
                         udg_autosend={1: send}, udg_mode_no_mass=no_mass,
                         udg_Footmen_Is_Level_2=level_two, udg_mode_overdrive=od)
            results = []
            for ff in (W, X):
                env = guard_env(**flags)
                translate_guards({n: ff[n] for n in names}, env)
                results.append([env[n]() for n in names])
            self.assertEqual(results[0], results[1])

    def test_mass_lifecycle_and_bonus_registration(self):
        before, after = source_settings(W), source_settings(X)
        self.assertEqual(before, after)
        self.assertEqual(after[:3], (90, 5, 148.5))
        self.assertEqual([after[3][i] for i in range(1, 6)], [3, 4, 5, 4, 4])
        self.assertEqual(after[4], 20)
        for n in ("Trig_Mass_START_Actions", "Trig_Mass_END_Actions",
                  "Trig_eight_mass_bonus_Actions", "InitTrig_eight_mass_bonus",
                  "InitTrig_Mass_START", "InitTrig_Mass_END"):
            self.assertEqual(r.tokens(W[n]), r.tokens(X[n]))
        for offset in (0, .1, 3.25, 10, 29.9):
            self.assertEqual(timeline(8, before, offset), timeline(8, after, offset))
        zero_offset = timeline(8, after, 0)
        self.assertEqual(sum(v for t, kind, v in zero_offset if kind == "bonus"), 20)
        self.assertEqual(sum(v for t, kind, v in zero_offset
                             if kind in ("regular", "bonus") and t <= 238.5), 60)
        self.assertIn("set udg_autosend[udg_X]=false", X["Trig_Mass_END_Actions"])
        self.assertIn("set udg_number_of_spawned_units[udg_X]=1", X["Trig_Mass_START_Actions"])

    def test_no_extra_xp_or_late_mass_system_enabled(self):
        with r.Archive(r.CFG["stormlib"], r.BASELINE) as a:
            old = r.functions(r.normalized(a.read("war3map.j")))
        for n in ("P67_Enabled", "P67_Start", "P80_Init", "FF_LateMassSpawn",
                  "Trig_Set_Exp_Bonus_Rate_Upon_Leveling_Actions",
                  "Trig_colossal_spawn_Actions", "Trig_colossal_death_Actions"):
            self.assertEqual(old[n], X[n])
        self.assertIn("return false", X["P67_Enabled"])


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(RestoreTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    report = {
        "tests": result.testsRun, "failures": len(result.failures),
        "errors": len(result.errors), "passed": result.wasSuccessful(),
        "type": "Source contracts, translated emitted guards, and timing model; NOT live Warcraft execution.",
    }
    (r.STAGE / "test-results.json").write_text(json.dumps(report, indent=2), encoding="utf8")
    raise SystemExit(0 if result.wasSuccessful() else 1)
