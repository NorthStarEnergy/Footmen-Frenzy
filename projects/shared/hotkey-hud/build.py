"""Build the command-card hotkey editor on each active Shared Balance map."""
import importlib.util
import json
from pathlib import Path
import re
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
STAGE = ROOT / "build/hotkey-hud"
spec = importlib.util.spec_from_file_location("timing", HERE.parent / "solo-ffa-tech-timing/build.py")
timing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(timing)

ICONS = (
    "BTNMove", "BTNStop", "BTNHoldPosition", "BTNPatrol",
    "BTNAttack", "", "", "BTNSelectHeroOn",
    "BTNDeathCoil", "BTNDeathPact", "BTNUnholyAura", "BTNAnimateDead",
)


def hud(script):
    """Keep the existing bindings and draw their editor as two Warcraft grids."""
    newline = b"\r\n" if b"\r\n" in script else b"\n"
    def replace(pattern, replacement):
        nonlocal script
        script, count = re.subn(pattern, lambda _: replacement.replace(b"\n", newline), script)
        assert count == 1, pattern

    replace(rb"(?m)^    call SpellKeysLabel\(\"Hero spells\"[^\r\n]*",
            b'    call SpellKeysLabel("Death Knight demo", 0.020, 0.046, 0.012)')
    replace(rb"(?m)^    call SpellKeysLabel\(\"Inventory\"[^\r\n]*",
            b'    call SpellKeysLabel("Inventory", 0.235, 0.046, 0.012)')
    cards = []
    for i, icon in enumerate(ICONS):
        x, y = 0.020 + (i % 4) * 0.049, 0.066 + (i // 4) * 0.040
        texture = (r"ReplaceableTextures\\CommandButtons\\" + icon + ".blp" if icon else
                   r"UI\\Widgets\\Console\\Human\\human-inventory-slotfiller.blp")
        cards.extend([
            '    set tile = BlzCreateFrameByType("BACKDROP", "FFHotkeyTile", spellKeysPanel, "", 0)',
            f'    call BlzFrameSetPoint(tile, FRAMEPOINT_TOPLEFT, spellKeysPanel, FRAMEPOINT_TOPLEFT, {x:.3f}, -{y:.3f})',
            '    call BlzFrameSetSize(tile, 0.043, 0.037)',
            f'    call BlzFrameSetTexture(tile, "{texture}", 0, true)',
        ])
    replace(rb'(?m)^    call SpellKeysLabel\("Death Knight demo"[^\r\n]*',
            ('    call SpellKeysLabel("Death Knight demo", 0.020, 0.046, 0.012)\n' +
             "\n".join(cards)).encode())
    replace(rb'(?m)(?<=^function SpellKeysInit takes framehandle ui returns nothing)\r?\n',
            b'\n    local framehandle tile\n')
    replace(rb'(?ms)^        if i < 4 then\r?\n            call BlzFrameSetPoint\(spellKeysRows\[i\].*?^        call BlzFrameSetSize\(spellKeysRows\[i\],[^\r\n]*', b'''        if i < 4 then
            call BlzFrameSetPoint(spellKeysRows[i], FRAMEPOINT_TOPLEFT, spellKeysPanel, FRAMEPOINT_TOPLEFT, 0.020+i*0.049, -0.169)
        else
            call BlzFrameSetPoint(spellKeysRows[i], FRAMEPOINT_TOPLEFT, spellKeysPanel, FRAMEPOINT_TOPLEFT, 0.235+ModuloInteger(i-4,2)*0.074, -0.066-((i-4)/2)*0.040)
        endif
        call BlzFrameSetSize(spellKeysRows[i], 0.048, 0.023)''')
    replace(rb'(?m)^            call BlzFrameSetText\(spellKeysRows\[i\], "Spell "[^\r\n]*',
            b'            call BlzFrameSetText(spellKeysRows[i], SpellKeysName(spellKeysBinding[i]))')
    replace(rb'(?m)^            call BlzFrameSetText\(spellKeysRows\[i\], "Item "[^\r\n]*',
            b'            call BlzFrameSetText(spellKeysRows[i], I2S(i-3) + ": " + SpellKeysName(spellKeysBinding[i]))')
    replace(rb'(?m)^            call BlzFrameSetText\(spellKeysRows\[i\], "Press key\.\.\."\)[^\r\n]*',
            b'            call BlzFrameSetText(spellKeysRows[i], "Press key")')
    return script


def build():
    previous = json.loads((timing.HERE / "delivery.json").read_bytes())
    previous["799x"] = json.loads((HERE.parent / "troop-balance-parity/delivery.json").read_bytes())["799x"]
    for key, record in previous.items():
        active = Path(record["installed"][0])
        name = active.stem.split(" Shared Balance")[0] + " Hotkey HUD v1.w3x"
        feature = HERE / "maps" / key
        stage = STAGE / "projects" / key
        baseline = feature / "release" / active.name
        if not baseline.exists():
            assert timing.support.sha(active) == record["sha256"]
            baseline.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(active, baseline)
        assert timing.support.sha(baseline) == record["sha256"]
        with timing.Archive(timing.DLL, baseline) as before:
            info = before.read("war3map.w3i")
            payloads = {"war3map.j": hud(before.read("war3map.j")),
                        "war3map.w3i": info[:28] + Path(name).stem.encode() + info[info.index(0, 28):]}
            for project in (feature, stage):
                src = project / "src"
                src.mkdir(parents=True, exist_ok=True)
                for entry, blob in payloads.items():
                    (src / entry).write_bytes(blob)
                meta = dict(map_type=Path(record["installed"][1]).parent.name,
                            release=baseline.name, sha256=record["sha256"], output=name)
                (project / "project.json").write_text(json.dumps(meta, indent=2), encoding="utf8")
            (stage / "release").mkdir(exist_ok=True)
            shutil.copy2(baseline, stage / "release" / baseline.name)
            shutil.copy2(ROOT / "tools.local.json", STAGE / "tools.local.json")
            output = STAGE / "build" / key / name
            if not output.exists():
                timing.support.build_map.ROOT = STAGE
                timing.support.build_map.build(key, name)
            with timing.Archive(timing.DLL, output) as after:
                checked = timing.verify_archive(before, after, payloads)
        print(f"{key}: checked {checked} archive entries")


if __name__ == "__main__":
    build()
