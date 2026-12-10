"""Exercise the packed SD draw routine and inspect the actual textures it references."""
import argparse
import ast
from collections import defaultdict
import json
from pathlib import Path
import re
import struct

from stage import Archive, ROOT


def verify(read, project):
    script = read("war3map.j").decode().replace("\r\n", "\n")
    imports = read("war3map.imp")[8:].split(b"\0")
    registered = {record[1:].decode("utf-8", errors="replace").lower() for record in imports if record and record[0] in (10, 13)}
    functions = {m[1]: m[0] for m in re.finditer(r"(?ms)^function (SDGround\w+)\b.*?^endfunction", script)}
    # Use the project's JASS interpreter for loops, arrays and integer division.
    source = (ROOT / "development/footmen/casino-v1/test_casino.py").read_text(encoding="utf-8")
    translator = dict(re=re, ast=ast, FUNCTIONS=functions)
    exec(source[source.index("def expr("):source.index("NOW =")], translator)
    drawn = []
    def create(path, width, height, depth, left, bottom, z, ox, oy, oz, layer):
        tile = dict(path=path, width=width, height=height, x=left, y=bottom, layer=layer)
        drawn.append(tile)
        return tile
    env = dict(SDGroundRevealed=True, RMinBJ=min, IMinBJ=min, I2R=float, I2S=str,
               ModuloInteger=lambda a,b: a % b, jdiv=translator["jdiv"], CreateImage=create,
               SetImageRenderAlways=lambda t,v: t.update(render=v), ShowImage=lambda t,v: t.update(show=v),
               SetImageColor=lambda t,*color: t.update(color=color))
    for key in ("Count", "Offer", "PickTeam", "Random", "Hero", "Color"):
        env["SDGround" + key] = defaultdict(int)
    for name in ("SDGroundImage", "SDGroundDraw"):
        tree = translator["Division"]().visit(ast.parse(translator["translate"](name)))
        exec(compile(ast.fix_missing_locations(tree), name, "exec"), env)
    roster = set(re.findall(r"set\s+udg_hero_type\[\d+\]\s*=\s*'(.{4})'", script))
    roster.update(code for code in ("HDk1", "HMu1", "HVg1", "HTf1") if "'" + code + "'" in script)
    assert roster
    ids = [int.from_bytes(code.encode("ascii"), "big") for code in sorted(roster)]
    assert len(ids) < 128
    teams = range(1, 9 if project == "ffa" else 5)
    for team in teams:
        drawn.clear()
        for i, raw in enumerate(ids, 1):
            env["SDGroundOffer"][128 * team + i] = raw
        env["SDGroundCount"][team] = len(ids)
        for slot, color in ((1, 0), (2, 4)):
            env["SDGroundPickTeam"][slot] = team
            env["SDGroundHero"][slot] = ids[0]
            env["SDGroundColor"][slot] = color
        env["SDGroundRandom"][2] = True
        env["SDGroundDraw"](team)
        expected = [fr"SDDraft\Team{team}.blp"] + [fr"SDDraft\Icons\{raw}.blp" for raw in ids] + [r"SDDraft\Random.blp"]
        assert [t["path"] for t in drawn if t["layer"] == 2] == expected
        marks = [t for t in drawn if t["layer"] == 1]
        assert [t["path"] for t in marks] == [r"SDDraft\Check0.blp", r"SDDraft\Check4.blp", r"SDDraft\Check4.blp"]
        assert marks[0]["x"] + marks[0]["width"] <= marks[1]["x"] + 0.0001
        assert all(t["render"] and t["show"] and t["path"].lower() in registered for t in drawn)
        assert [t["path"] for t in drawn if "color" in t] == [expected[1], expected[-1]]
    textures = set(expected[1:]) | {fr"SDDraft\Team{team}.blp" for team in teams}
    textures.update(fr"SDDraft\Check{color}.blp" for color in range(25))
    for name in textures:
        data = read(name)
        magic, encoding, depth, width, height = struct.unpack_from("<4s4I", data)
        assert name.lower() in registered and (magic, encoding, depth) == (b"BLP1", 1, 8), name
        assert height == 64 and width == (256 if "\\Team" in name else 64), name
        for level in range(3):
            offset = struct.unpack_from("<I", data, 28 + 4 * level)[0]
            pixels = (width >> level) * (height >> level)
            alpha = data[offset + pixels:offset + 2 * pixels]
            assert len(alpha) == pixels and min(alpha) == 0 and max(alpha) > 128, name
    print(f"{project}: {len(ids)} roster portraits, {len(teams)} team boards, picked, unpicked and Random overlays passed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", choices=("799x", "solo", "ffa"))
    parser.add_argument("map", type=Path)
    args = parser.parse_args()
    dll = json.loads((ROOT / "tools.local.json").read_text())["stormlib"]
    with Archive(dll, args.map) as archive:
        verify(archive.read, args.project)
