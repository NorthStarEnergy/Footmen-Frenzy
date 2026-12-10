"""Apply the opening mass to an extracted Solo or FFA src directory before Build-Map."""
import argparse
import re
import struct
from pathlib import Path


HERE = Path(__file__).resolve().parent


def once(text, old, new):
    if text.count(old) != 1:
        raise ValueError(f"Expected one {old[:72]!r}")
    return text.replace(old, new)


def function(text, name):
    matches = re.findall(r"(?ms)^function " + name + r" takes .*?^endfunction\b", text)
    if len(matches) != 1:
        raise ValueError(f"Expected one definition of {name}")
    return matches[0]


def template(name):
    return (HERE / name).read_text(encoding="utf-8").strip()


def solo(text):
    if "function SoloFootsMassPlaceStep takes" in text:
        return text
    # Some releases still carry the dormant 1.7 timer and its raw CreateUnit path.
    for name in ("SoloFootsMassSpawnTick", "SoloFootsMassCastRoar", "SoloFootsMassSpawnBatch"):
        if f"function {name} takes" in text:
            text = once(text, function(text, name) + "\n", "")
    text = once(text, "integer sf_mass_pool_count=0",
                "integer array sf_mass_count\nstring array sf_mass_stats_key")
    text = once(text, "    call TimerStart(sf_mass_delay_timer, ( udg_t_premass - 2.00 ), false, null)",
                "    call TimerStart(sf_mass_delay_timer, 2.00, true, null)")
    text = once(text, function(text, "Trig_Foot_Spawn_Actions"), """function Trig_Foot_Spawn_Actions takes nothing returns nothing
    if not sf_mass_pool_released and TimerGetRemaining(udg_timer_premass) > 0.00 then
        call ExecuteFunc("SoloFootsMassRefreshStats")
    endif
endfunction""")
    start = text.index("function SoloFootsMassStore takes")
    end = text.index("function SoloFootsMassPositionHeroes takes", start)
    expected = {"SoloFootsMassStore", "SoloFootsMassPreloadTeam", "SoloFootsMassPreload",
                "SoloFootsMassRefreshTeamStats", "SoloFootsMassRefreshStats"}
    if set(re.findall(r"(?m)^function (\w+) takes", text[start:end])) != expected:
        raise ValueError("Solo mass helpers changed")
    text = text[:start] + template("solo.j") + "\n\n" + text[end:]
    release = function(text, "SoloFootsMassRelease")
    profile = "call PF_SoloArmy(u)" if "call PF_SoloArmy(u)" in release else ""
    return once(text, release, template("solo_release.j").replace("// PROFILE_ARMY", profile))


def ffa(text):
    if "function SF_PreloadOpeningSeat takes" in text:
        return text
    spawn = function(text, "Trig_Foot_Spawn_Actions")
    # Carry this version's radius, lateral spacing, facing and placement order forward.
    start = spawn.index("                set side=")
    end = spawn.index("                set i=i + 1", start)
    placement = "\n".join(line[8:] for line in spawn[start:end].rstrip().splitlines())
    if "exitwhen i >= 86" not in spawn or placement.count("CreateUnit(") != 1:
        raise ValueError("FFA opening size or placement changed")
    block = template("ffa.j").replace("        // FFA_PLACEMENT", placement)
    if "ModuloInteger(i, 2) * 2 - 1" in placement and placement.count("side") == 1:
        block = block.replace("    local integer side\n", "").replace(
            "        set side=ModuloInteger(i, 2) * 2 - 1\n", "")
    text = once(text, spawn, block)
    text = once(text, "real array SF_Angle\n",
                "real array SF_Angle\nunit array SF_OpeningFoot\ninteger SF_OpeningSeat=0\n")
    return once(text, "    call SF_Initialize()\n",
                "    call SF_Initialize()\n    call SF_PreloadOpening()\n")


def patch_jass(data, family):
    text = data.decode("utf-8")
    separator = "\r\n" if "\r\n" in text else "\n"
    result = {"solo": solo, "ffa": ffa}[family](text.replace("\r\n", "\n"))
    return result.replace("\n", separator).encode("utf-8")


def patch_wct(data):
    # Compact FFA WCT stores the runtime as a length-prefixed NUL-terminated string.
    offset = data.index(b"\0", 4) + 1
    length, = struct.unpack_from("<I", data, offset)
    start = offset + 4
    if data[start + length - 1:start + length] != b"\0":
        raise ValueError("Invalid FFA custom text length")
    patched = patch_jass(data[start:start + length - 1], "ffa") + b"\0"
    return data[:offset] + struct.pack("<I", len(patched)) + patched + data[start + length:]


def prepare(family, src):
    script = src / "war3map.j"
    updates = {script: patch_jass(script.read_bytes(), family)}
    if family == "ffa":
        editor = src / "war3map.wct"
        updates[editor] = patch_wct(editor.read_bytes())
    for path, content in updates.items():
        if path.read_bytes() != content:
            path.write_bytes(content)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=("solo", "ffa"))
    parser.add_argument("src", type=Path)
    args = parser.parse_args()
    prepare(args.family, args.src)
