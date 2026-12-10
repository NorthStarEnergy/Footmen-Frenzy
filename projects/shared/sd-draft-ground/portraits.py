"""Apply the west plateau portrait layers to an existing map's SD renderer."""
from pathlib import Path
import re
import struct


ART = Path(__file__).parent / "SDDraft"


def portrait_layers(script):
    start = script.index(b"function SDGroundDraw takes")
    end = script.index(b"endfunction", start)
    body = script[start:end]
    if b"local integer portraitLayer = 2" in body:
        return script
    eol = b"\r\n" if b"\r\n" in body else b"\n"
    old = b"    local integer columns = "
    body = body.replace(old, eol.join([
        b"    // Draw the board on the indicator layer, with picks on the selection layer above it.",
        b"    local integer portraitLayer = 2",
        b"    local integer checkLayer = 1",
        old,
    ]), 1)
    def layer(match):
        line, kind, previous = match.group(0, 1, 2)
        overlay = kind == b"Check"
        if previous != (b"2" if overlay else b"4"):
            raise ValueError(f"Unexpected draft image call: {line!r}")
        return line[:-2] + (b"checkLayer)" if overlay else b"portraitLayer)")
    body, count = re.subn(rb'SDGroundImage\("(Team|Icons|Random|Check)[^\r\n]*, ([0-9])\)', layer, body)
    if count != body.count(b"SDGroundImage(") or count not in (3, 4):
        raise ValueError("Unrecognized SD board layout")
    # Keep picked faces readable and line up multiple checks along the bottom right.
    for old, new in [
        (b"SetImageColor(decal, 108, 108, 108, 255)", b"SetImageColor(decal, 212, 212, 212, 255)"),
        (b"x - checkSize * I2R(marks - 1) * 0.5", b"x + size * 0.45 - checkSize * (I2R(marks) - 0.5)"),
    ]:
        if body.count(old) != 1:
            raise ValueError(f"Unexpected SD pick mark layout: {old!r}")
        body = body.replace(old, new)
    return script[:start] + body + script[end:]


def register_art(imports):
    """Keep the board's custom-path textures registered across World Editor saves."""
    version, count = struct.unpack_from("<II", imports)
    records = imports[8:].split(b"\0")
    if version != 1 or len(records) != count + 1 or records[-1] or not all(records[:-1]):
        raise ValueError("Unrecognized Warcraft import table")
    existing = {record[1:].lower() for record in records[:-1] if record[0] in (10, 13)}
    paths = sorted(str(p.relative_to(ART.parent)).replace("/", "\\").encode() for p in ART.rglob("*.blp"))
    additions = [b"\x0d" + path + b"\0" for path in paths if path.lower() not in existing]
    return struct.pack("<II", version, count + len(additions)) + imports[8:] + b"".join(additions)


def remember_eligible(script):
    """799X's personal taverns can filter heroes out of the candidate pool."""
    if b"function DraftRefreshPub takes integer pn" not in script:
        return script
    eol = b"\r\n" if b"\r\n" in script else b"\n"
    old = b"        call SDGroundRemember(team, id)" + eol
    anchor = b"        if not DraftTaken[team*256+i] and DraftEligible(team,id) then" + eol
    hook = anchor + b"            call SDGroundRemember(team, id)" + eol
    if hook in script:
        return script
    if script.count(old) != 1 or script.count(anchor) != 1:
        raise ValueError("Cannot locate 799X personal tavern offer filter")
    return script.replace(old, b"").replace(anchor, hook)
