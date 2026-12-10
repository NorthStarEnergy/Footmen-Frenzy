"""Check the opening mass in a packed build, including a comparison with the played map."""
import argparse
import json
import re
import sys
from pathlib import Path

from prepare import function

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
from map_archive import Archive


def verify(family, parent, output):
    dll = json.loads((ROOT / "tools.local.json").read_text())["stormlib"]
    with Archive(dll, parent) as before, Archive(dll, output) as after:
        old = before.read("war3map.j").decode().replace("\r\n", "\n")
        script = after.read("war3map.j").decode().replace("\r\n", "\n")
        if family == "solo":
            # The reference can be the archived played 1.7 itself.
            rows = re.findall(r"call SoloFootsMassSpawnBatch\(Player\((\d+)\), (\d+), ([-.\d]+), ([-.\d]+)\)",
                              function(old, "SoloFootsMassSpawnTick"))
            expected = [(str(int(slot) + 1), count, x, y) for slot, count, x, y in rows]
            actual = re.findall(r"call SoloFootsMassPlaceBatch\((\d+), (\d+), ([-.\d]+), ([-.\d]+)\)",
                                function(script, "SoloFootsMassPlaceStep"))
            assert len(rows) == 36 and actual == expected, "Historical Solo placement changed"
            counts = [sum(int(n) for p, n, _, _ in actual if int(p) == pn) for pn in (1, 5, 8, 12)]
            assert counts == [85, 85, 81, 81]
            preload = function(script, "SoloFootsMassPreload")
            assert preload.index('ExecuteFunc("SoloFootsMassPlaceStep")') < preload.index('ExecuteFunc("SoloFootsMassParkTeam")')
            assert "call SoloFootsMassPreload()" in function(script, "main")
            assert 'ExecuteFunc("SoloFootsMassRelease")' in function(script, "Trig_Mass_START_Actions")
            park = function(script, "SoloFootsMassParkTeam")
            place = function(script, "SoloFootsMassPlaceBatch")
            release = function(script, "SoloFootsMassReleaseTeam")
            assert "SetUnitPosition(u, x, y)" in place
            assert "SoloFootsMassRefreshTeamStats" not in release
        else:
            place = function(script, "SF_PreloadOpeningSeat")
            spawn = function(old, "Trig_Foot_Spawn_Actions")
            expected = [line.strip() for line in spawn.splitlines()
                        if line.strip().startswith(("set r=", "set lateral=", "set u=CreateUnit"))]
            assert len(expected) == 3 and all(line in place for line in expected)
            assert "exitwhen i >= 86" in place
            main = function(script, "main")
            assert main.index("call SF_Initialize()") < main.index("call SF_PreloadOpening()")
            assert "udg_timer_premass" in function(script, "InitTrig_Foot_Spawn")
            release = function(script, "SF_ReleaseOpeningSeat")
            assert 'ExecuteFunc("SF_ReleaseOpeningSeat")' in function(script, "Trig_Foot_Spawn_Actions")
            wct = after.read("war3map.wct").decode(errors="replace").replace("\r\n", "\n")
            for name in ("SF_PreloadOpeningSeat", "SF_ReleaseOpeningSeat", "Trig_Foot_Spawn_Actions"):
                assert function(wct, name) == function(script, name), f"FFA editor mismatch in {name}"
            park = place
        assert "PauseUnit(u, true)" in place
        for native, hidden, active in (("ShowUnit", "false", "true"), ("SetUnitPathing", "false", "true"),
                                       ("SetUnitUseFood", "false", "true"), ("SetUnitInvulnerable", "true", "false")):
            assert f"{native}(u, {hidden})" in park and f"{native}(u, {active})" in release
        assert "PauseUnit(u, false)" in release and "RemoveUnit(u)" in release
        for call in ("CreateUnit(", "SetUnitPosition(", "SetUnitX(", "SetUnitY("):
            assert call not in release, f"Opening release includes {call}"
    print(f"{family}: packed placement, preload, release and state checks passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=("solo", "ffa"))
    parser.add_argument("parent", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    verify(args.family, args.parent, args.output)
