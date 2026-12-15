"""Read-only validation for 799X W-RC6 Rewards. Requires the local project StormLib settings."""
import argparse
from collections import Counter
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from map_archive import Archive, parse_object_data
from wiki.map_values import string_table
DLL = json.loads((ROOT / 'tools.local.json').read_bytes())['stormlib']
W = '830b60abd5c7cae999b5b562925d7a54c2b5ed96238277f7431eab9660bc409a'
CONTROL = '0894207620249a9135a83f6c7cbbe93ef7daa728387b57f9f1d4d400ab96c0f6'
NAME = '799X W-RC6 Rewards v1'
RATES = ['Trig_Set_Exp_Bonus_Rate_Upon_Leveling_Actions',
         'Trig_Set_Exp_Bonus_Rate_Upon_Leveling_Func002Func002A']
FOOT = 'Trig_Foot_Exp_system_Func002Func013C'


def check(value, label):
    if not value:
        raise ValueError(label)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def functions(data):
    text = data.decode('utf-8-sig').replace('\r\n', '\n')
    f = {}
    for m in re.finditer(r'(?ms)^[ \t]*function[ \t]+(\w+)[ \t]+takes\b.*?^[ \t]*endfunction\b', text):
        check(m[1] not in f, 'Duplicate function ' + m[1])
        f[m[1]] = m[0]
    return f


def norm(s):
    return re.sub(r'\s+', '', re.sub(r'//.*', '', s))


def table(fns):
    # Preserve writes by trigger so the timed and mode-specific overrides cannot mask one another.
    pattern = re.compile(r"(?m)^[ \t]*set\s+udg_(unit_level|unit_bounty_base|unit_bounty_dice_sides|unit_bounty_num_dice|hero_bounty_base)\[(\d+)\]\s*=\s*(\d+)[ \t]*$")
    return [(k, tag, int(i), int(n)) for k in sorted(fns) for tag, i, n in pattern.findall(fns[k])]


def object_fields(data, extended):
    out = {}
    for group in parse_object_data(data, extended=extended)[1]:
        for ids, mods in group:
            unit = ids[:4] if ids[4:8] == bytes(4) else ids[4:8]
            check(unit not in out, 'Repeated ID ' + str(unit))
            out[unit] = {}
            for key, kind, value, _ in mods:
                if key in (b'ulev', b'ubba', b'ubdi', b'ubsi', b'ulba', b'ulbd', b'ulbs', b'Ixpg', b'Ntm4'):
                    out[unit].setdefault(key, []).append((kind, value))
    return out


def verify(candidate, reference, control, generated):
    check(sha(reference.read_bytes()) == W, 'Need the original W-RC6 archive')
    check(sha(control.read_bytes()) == CONTROL, 'Need the Dec 15 combined control')
    spec = importlib.util.spec_from_file_location('archive_check', HERE.parent / '799x-rc6-mass/restore.py')
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    with Archive(DLL, reference) as w, Archive(DLL, control) as b, Archive(DLL, candidate) as c:
        for arch in (b, c):
            for n in ('war3map.j', 'war3map.w3u', 'war3map.wts', 'war3map.w3i', 'war3map.w3a',
                      'war3mapSkin.w3u', 'war3mapSkin.w3a', 'war3mapMisc.txt', '(listfile)', '(attributes)', '(signature)'):
                try:
                    arch.read(n)
                except KeyError:
                    pass
        p, q = [set(mod.enumerate_entries(arch)) for arch in (b, c)]
        check(p == q and len(q) == 1445, 'MPQ membership')
        changed = sorted(n for n in q if b.read(n) != c.read(n))
        check(set(changed) == {'war3map.w3u', 'war3map.j', 'war3map.wts', '(attributes)'}, changed)
        old, new = [string_table(arch.read('war3map.wts')) for arch in (b, c)]
        check(new == {**old, 1: NAME}, 'Only the map title should change')
        data = c.read('war3map.j')
        check(data == generated.read_bytes(), 'Packed JASS differs from the compiled source')
        original, actual = functions(w.read('war3map.j')), functions(data)
        callbacks = [k for k in original if re.search('Unit_Experience_System|Foot_Exp_system|Exp_Bonus_Rate', k)]
        check(len(callbacks) == 40, 'Reference XP callback count')
        for k in callbacks:
            expected = original[k]
            if k == FOOT:
                expected = expected.replace("GetUnitTypeId(udg_ExpDeadUnit_Foot) == 'hfoo'",
                    "GetUnitTypeId(udg_ExpDeadUnit_Foot) == 'hfoo' or GetUnitTypeId(udg_ExpDeadUnit_Foot) == 'h060'")
            elif k in RATES:
                expected = functions((HERE / 'level-four.j').read_bytes())[k]
            check(norm(expected) == norm(actual[k]), k)
        for k in ['Trig_Multiboard_Update_Actions', 'Trig_HERO_Blademaster_Illusions_Actions',
                  'Trig_MH_shop_click_Actions', 'Trig_set_hero_bounty_Actions', 'Trig_set_hero_bounty_update_Actions',
                  'Trig_Footy_Bounty_Increase_Delay_Actions', 'InitTrig_Footy_Bounty_Increase_Delay',
                  'InitTrig_Bounty_Timer_1', 'Trig_Bounty_Timer_1_Actions', 'Trig_MODE_set_bounties_Actions',
                  'Trig_Footmen_Level_2_Actions', 'InitTrig_Footmen_Level_2', 'Trig_bounty_Actions', 'Trig_Turtle_bounty_Actions']:
            check(norm(original[k]) == norm(actual[k]), k)
        check(not re.search(rb'\b(?:P78_|P79_|P80_|C77_|FF_RewardDeath|P67_(?!Enabled))', data), 'Replacement reward code')
        check(norm(actual['P67_Enabled']) == 'functionP67_Enabledtakesnothingreturnsbooleanreturnfalseendfunction', 'Public override')
        check('SetPlayerFlagBJ(PLAYER_STATE_GIVES_BOUNTY,true,ConvertedPlayer(udg_X))' in norm(actual['Trig_init_Actions']), 'Native bounty')
        check('2820.00' in actual['FFGS_InitSettings'] and 'udg_timer_BountyIncrease,false,ffgs_bounty_increase_seconds' in norm(actual['Trig_start_timers_Actions']), 'Timed bounty')
        for k in ('Unit_Experience_System', 'Foot_Exp_system', 'Set_Exp_Bonus_Rate_Upon_Leveling',
                  'Footy_Bounty_Increase_Delay', 'Footmen_Level_2', 'Bounty_Timer_1', 'set_hero_bounty', 'set_hero_bounty_update'):
            check(norm(actual['FF_Editor_InitTriggers']).count('callInitTrig_'+k+'()') == 1, 'Registration '+k)
        writes = table(original)
        check(writes == table(actual), 'Runtime XP levels and bounty writes')
        check(len(writes) == 269, len(writes))
        matched = {}
        for n in ('war3map.w3u', 'war3mapSkin.w3u', 'war3map.w3a', 'war3mapSkin.w3a'):
            a, z = [object_fields(arch.read(n), n.endswith('w3a')) for arch in (w, c)]
            common = a.keys() & z.keys()
            check(all(a[uid] == z[uid] for uid in common), (n, [uid for uid in common if a[uid] != z[uid]][:12]))
            if n == 'war3map.w3u':
                for prev, current in [(b'hfoo', b'h060'), (b'n013', b'n02F'), (b'n016', b'n030')]:
                    check(a[prev] == z[current], current)
                before = parse_object_data(b.read(n))
                expected = 0
                for group in before[1]:
                    for ids, mods in group:
                        if ids[4:8] in (b'n00U', b'n01P'):
                            for field in mods:
                                if field[0] == b'ulev':
                                    expected += 1
                                    field[2] = (15 if ids[4:8] == b'n00U' else 20).to_bytes(4, 'little')
                check(expected == 2 and before == parse_object_data(c.read(n)), 'Only two level edits are permitted')
            matched[n] = len(common)
        def constants(arch):
            return sorted(x.strip() for x in arch.read('war3mapMisc.txt').splitlines() if b'=' in x and not x.startswith(b'DependencyOr='))
        check(constants(w) == constants(c), 'Gameplay constants')
        return dict(project='799x', verified=True, output=candidate.name, sha256=sha(candidate.read_bytes()),
                    reference_sha256=W, integration_control_sha256=CONTROL, archive_entries=len(q), changed_entries=changed,
                    xp_callbacks=len(callbacks), corrected_callbacks=RATES, footman_equivalent='h060 matches hfoo',
                    runtime_reward_writes=dict(Counter(x[1] for x in writes)), shared_object_records=matched,
                    jass_sha256=sha(data), live_test=False)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('candidate', type=Path)
    p.add_argument('--reference', type=Path, default=ROOT/'build/RC6-review/evidence/archives/W.w3x')
    p.add_argument('--control', type=Path, default=ROOT/'build/merge-dec15/control/build/799x/799x-integration-check.w3x')
    p.add_argument('--script', type=Path, default=ROOT/'build/merge-dec15/w-reference/build/799x/war3map.j')
    p.add_argument('--out', type=Path)
    a = p.parse_args()
    result = json.dumps(verify(a.candidate, a.reference, a.control, a.script), indent=2)
    if a.out:
        a.out.write_text(result+'\n', encoding='utf-8')
    print(result)
