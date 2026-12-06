"""Remove the legacy 799X player-bound-item triggers from runtime and editor source."""
import re
import struct


def remove_binding(script: bytes) -> bytes:
    """Keep ordinary item rules and recipes and remove only their ownership guards."""
    definitions = rb"(?ms)^function PBI_\w+ takes\b.*?^endfunction[ \t]*\r?\n"
    script, functions = re.subn(definitions, b"", script)
    script, guards = re.subn(
        rb"(?m)^[ \t]*call TriggerAddCondition\(gg_trg_\w+, Condition\(function PBI_Allowed\)\)[ \t]*\r?\n",
        b"", script,
    )
    script, init = re.subn(rb"(?m)^[ \t]*call PBI_Init\(\)[ \t]*\r?\n", b"", script)
    if functions not in (6, 7) or guards != 25 or init != 1 or b"PBI_" in script:
        raise ValueError(f"Unexpected legacy layout ({functions} functions, {guards} guards, {init} initializers)")
    return script


def remove_editor_binding(wct: bytes) -> bytes:
    """Rewrite only the custom-text record containing the legacy triggers."""
    if wct[:8] != struct.pack("<II", 0x80000004, 1):
        raise ValueError("Unexpected WCT version")
    pos = wct.index(b"\0", 8) + 1
    result = bytearray(wct[:pos])
    changed = 0
    while pos < len(wct):
        n, = struct.unpack_from("<I", wct, pos)
        record = wct[pos+4:pos+4+n]
        if len(record) != n:
            raise ValueError("Truncated WCT")
        if b"PBI_" in record:
            record = remove_binding(record)
            changed += 1
        result.extend(struct.pack("<I", len(record)) + record)
        pos += 4 + n
    if changed != 1:
        raise ValueError("Expected one FF Runtime record")
    return bytes(result)
