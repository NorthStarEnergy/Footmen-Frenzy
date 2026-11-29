"""Insert the RJE Development Payload objective into a development map script."""
from pathlib import Path
import re


def integrate(script: bytes, family: str) -> bytes:
    if family not in ('799x', 'solo', 'ffa'):
        raise ValueError(f'Unsupported payload family: {family}')
    module = Path(__file__).with_name('payload.j').read_bytes().replace(b'\r\n', b'\n')
    config, functions = module.split(b'\nendglobals\n', 1)
    declarations = config.split(b'\nglobals\n', 1)[1]
    functions = functions.replace(b'PAYLOAD_FFA', b'false' if family == '799x' else b'true')
    newline = b'\r\n' if b'\r\n' in script else b'\n'

    def section(label, body):
        start = b'// BEGIN shared payload ' + label
        end = b'// END shared payload ' + label
        return start, end, newline.join([start, body.strip(b'\n').replace(b'\n', newline), end, b''])

    for label, body, anchor in [
        (b'globals', declarations, rb'(?m)^endglobals\b'),
        (b'functions', functions, rb'(?m)^function Trig_init_Actions takes nothing returns nothing'),
    ]:
        start, end, block = section(label, body)
        if start in script:
            pattern = re.escape(start) + rb'.*?' + re.escape(end) + rb'\r?\n'
            script, count = re.subn(pattern, lambda _: block, script, flags=re.S)
        else:
            script, count = re.subn(anchor, lambda m: block + m[0], script, count=1)
        if count != 1:
            raise ValueError(f'Cannot locate unique payload {label!r} insertion point')
    init = re.search(rb'(?ms)^function Trig_init_Actions takes nothing returns nothing\b.*?^endfunction', script)
    if not init:
        raise ValueError('Cannot locate map initialization trigger')
    if b'call PayloadInit()' not in init[0]:
        pos = init.end() - len(b'endfunction')
        script = script[:pos] + b'    call PayloadInit()' + newline + script[pos:]
    return script
