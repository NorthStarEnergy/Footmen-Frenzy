"""Verify the packed Sniper changes, parity, and unrelated object preservation."""
import json
import math
import re
from pathlib import Path
from stage import ROOT, HERE, DEST, FAMILIES, DAMAGE, HERO_STUN, ARMOR, SNIPER_FAERIE, number, sha, Objects, Archive

cfg = json.loads((ROOT / 'tools.local.json').read_bytes())
inputs = json.loads((HERE / 'inputs.json').read_bytes())
parity = {}
reports = {}
for key in FAMILIES:
    m = inputs[key]
    baseline = DEST / 'projects' / key / 'release' / Path(m['source']).name
    output = DEST / 'build' / key / m['output']
    assert sha(baseline.read_bytes()) == m['sha256']
    with Archive(cfg['stormlib'], baseline) as old, Archive(cfg['stormlib'], output) as new:
        game = Objects(new.read('war3map.w3a'), True)
        skin = Objects(new.read('war3mapSkin.w3a'), True)
        for rank in range(1, 7):
            assert math.isclose(number(game, 'AREW', 'Owk1', rank), .75)
            assert number(game, 'ARPA', 'adur', rank) == number(game, 'ARPA', 'ahdu', rank) == 5
            assert number(game, 'ARPA', 'amcs', rank) == number(game, 'ARPA', 'acdn', rank) == 0
            assert number(game, SNIPER_FAERIE, 'Fae1', rank) == ARMOR[rank - 1]
            assert number(game, 'A0OF', 'Htb1', rank) == number(game, 'A0OF', 'amcs', rank) == number(game, 'A0OF', 'acdn', rank) == 0
            assert number(game, 'A0OF', 'ahdu', rank) == HERO_STUN[rank - 1]
            for ptr in range(1, 5):
                assert number(game, 'A0OE', f'Ucs{ptr}', rank) == 0
            assert str(DAMAGE[rank - 1]) in skin.string('A0OE', 'aub1', rank)
        assert math.isclose(number(game, 'AREW', 'Owk2', 1), .10, abs_tol=1e-7)
        assert number(game, 'A08W', 'alev', 0) == 3
        for rank in range(1, 4):
            for ptr in range(1, 5):
                assert number(game, 'A08W', f'Osh{ptr}', rank) == 0
            assert str([1500, 1750, 2000][rank - 1]) in skin.string('A08W', 'aub1', rank)
        touched = {}
        for entry in ['war3map.w3a', 'war3mapSkin.w3a', 'war3map.w3u', 'war3mapSkin.w3u']:
            before, after = (Objects(a.read(entry), entry.endswith('w3a')) for a in [old, new])
            changes = {uid for uid in before.idx.keys() | after.idx.keys() if before.idx.get(uid) != after.idx.get(uid)}
            expected = {'AREW', 'ARPA', 'A0OE', 'A0OF', 'A08W', SNIPER_FAERIE} if entry.endswith('w3a') else {'H036'}
            assert changes <= expected, (key, entry, changes)
            touched[entry] = sorted(changes)
            # Original Faerie Fire remains byte-for-byte unchanged.
            if entry.endswith('w3a'):
                assert before.idx['Afae'] == after.idx['Afae']
                for uid in expected:
                    value = after.idx[uid]
                    if (entry, uid) in parity:
                        assert parity[entry, uid] == value, (key, entry, uid)
                    parity[entry, uid] = value
        units = Objects(new.read('war3map.w3u'), False)
        assert units.string('H036', 'uhab') == 'AREW,A0OE,Asnf,A08W'
        assert 'O00G' not in units.idx
        items = Objects(new.read('war3map.w3t'), False)
        assert int.from_bytes(items.find('hval', 'igol', 0)[2], 'little') == 400
        j = new.read('war3map.j').decode('utf8')
        before_j = old.read('war3map.j').decode('utf8')
        functions = lambda s: dict(re.findall(r'(?ms)^(function (\w+) takes.*?^endfunction)', s))
        # Compare by function name, allowing only the five targeted runtime changes.
        parse = lambda s: {name: body for body, name in functions(s).items()}
        a, b = parse(before_j), parse(j)
        assert a.keys() == b.keys()
        changed_functions = {name for name in a if a[name] != b[name]}
        assert changed_functions == {
            'Trig_Searing_Bullet_Actions',
            'Trig_SovietSniper_Golovu_Shot_Loop_Func002A',
            'Trig_SovietSniper_Reposition_Cast_Actions',
            'Trig_SovietSniper_Reposition_Loop_Func002Func004C',
            'Trig_SovietSniper_Reposition_Loop_Func002A'}
        assert "'AREP'" not in j and "'BREI'" not in j
        assert "UnitHasBuffBJ(udg_SovietSniper, 'REPO')" in j
        assert 'FF_SniperFadeRemaining[udg_SovietSniper_CV]=0.76' in j
        assert 'FF_SniperSavedRange0[udg_SovietSniper_CV]' in j
        for rank, value in enumerate(DAMAGE, 1):
            assert f'set udg_QS_Damage[{rank}]={value:.2f}' in j
        assert 'set udg_SovietSniper_Integer[1]=( 25 + ( 5 * udg_SovietSniper_Integer[0] ) )' in j
        for rank, value in enumerate([450, 600, 900], 1):
            assert f'set udg_SovietSniper_GS_Damage_Per_Lvl[{rank}]={value:.2f}' in j
        reports[key] = dict(output=str(output), sha256=sha(output.read_bytes()),
                            changed_objects=touched, changed_functions=sorted(changed_functions), verified=True)
        print(key, 'packed values, tooltip data, three-map parity, and unrelated objects verified')
(DEST / 'sniper-verification.json').write_text(json.dumps(reports, indent=2) + '\n')
