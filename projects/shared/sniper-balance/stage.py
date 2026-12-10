"""Stage the approved Sniper nerf over exact installed predecessors; build via Build-Map.ps1."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT / 'tools'), str(ROOT / 'projects/shared/hero-balance-set-5')]
from map_archive import Archive
from build import Objects, change_function, replace1

DEST = ROOT / 'build/sniper-balance-v1'
FAMILIES = {'799x': '799X', 'solo': 'Solo Foots', 'ffa': 'FFA Foots'}
DAMAGE = [125, 200, 275, 350, 450, 550]
HERO_STUN = [1, 1.25, 1.5, 1.75, 2, 2]
ARMOR = [3, 4, 5, 6, 8, 10]
MOVEMENT = [10, 15, 20, 25, 30, 35]
ATTACK_SPEED = [25, 50, 70, 80, 90, 100]
INVIS = [14, 14, 15, 15, 16, 17]
BACKSTAB = [75, 140, 180, 225, 275, 325]
SNIPER_FAERIE = 'Asnf'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def number(o, uid, field, level):
    m = o.find(uid, field, level)
    assert m, (uid, field, level)
    return struct.unpack('<i' if m[1] == 0 else '<f', m[2][8:])[0]


def patch_jass(j):
    assert 'FF_SniperFadeRemaining' not in j
    j = replace1(j, r'(?m)^endglobals', '\n'.join([
        'real array FF_SniperFadeRemaining',
        'real array FF_SniperSavedRange0',
        'real array FF_SniperSavedRange1',
        'real array FF_SniperSavedAcquire',
        'endglobals']))
    for rank, value in enumerate(DAMAGE, 1):
        j = replace1(j, rf'set udg_QS_Damage\[{rank}\]=[0-9.]+',
                     f'set udg_QS_Damage[{rank}]={value:.2f}')
    j = replace1(j, r'set udg_SovietSniper_Integer\[1\]=\( 60 \+ \( 5 \* udg_SovietSniper_Integer\[0\] \) \)',
                 'set udg_SovietSniper_Integer[1]=( 25 + ( 5 * udg_SovietSniper_Integer[0] ) )')
    # Match the visible projectile's endpoint to the damage line as well.
    j = change_function(j, 'Trig_SovietSniper_Golovu_Shot_Loop_Func002A', lambda s:
        replace1(s, r'PolarProjectionBJ\(udg_SovietSniper_Point\[0\], 2000.00,',
                 'PolarProjectionBJ(udg_SovietSniper_Point[0], ( 1250.00 + 250.00 * I2R(udg_SovietSniper_Integer[0]) ),'))
    def cast(s):
        anchor = '        // Add Attack Range:'
        assert s.count(anchor) == 1
        s = s.replace(anchor, '\n'.join([
            '        set FF_SniperSavedRange0[udg_SovietSniper_CV]=BlzGetUnitWeaponRealField(udg_SovietSniper, UNIT_WEAPON_RF_ATTACK_RANGE, 0)',
            '        set FF_SniperSavedRange1[udg_SovietSniper_CV]=BlzGetUnitWeaponRealField(udg_SovietSniper, UNIT_WEAPON_RF_ATTACK_RANGE, 1)',
            '        set FF_SniperSavedAcquire[udg_SovietSniper_CV]=GetUnitAcquireRange(udg_SovietSniper)',
            anchor]))
        anchor = '    set udg_SovietSniper_RP_Atk_On[udg_SovietSniper_CV]=false'
        s = s.replace(anchor, anchor + '\n    set FF_SniperFadeRemaining[udg_SovietSniper_CV]=0.76\n    call UnitRemoveAbility(udg_SovietSniper, \'BRES\')')
        return s
    j = change_function(j, 'Trig_SovietSniper_Reposition_Cast_Actions', cast)
    j = change_function(j, 'Trig_SovietSniper_Reposition_Loop_Func002Func004C',
                        lambda s: s.replace("'BREI'", "'REPO'"))
    def loop(s):
        anchor = '    set udg_SovietSniper_CV=GetUnitUserData(udg_SovietSniper)'
        assert s.count(anchor) == 1 and s.count("'AREP'") == 1
        s = s.replace(anchor, anchor + '\n' + '\n'.join([
            '    // Wait for the 0.75-second fade before checking the invisibility buff.',
            '    if FF_SniperFadeRemaining[udg_SovietSniper_CV] > 0.00 and IsUnitAliveBJ(udg_SovietSniper) then',
            '        set FF_SniperFadeRemaining[udg_SovietSniper_CV]=FF_SniperFadeRemaining[udg_SovietSniper_CV]-0.02',
            '        return',
            '    endif']))
        s = s.replace("'AREP'", "'AREW'").replace('for 3 seconds:', 'for 5 seconds:')
        # Restore the captured range instead of permanently overwriting it with 300/350.
        s = re.sub(r'(UNIT_WEAPON_RF_ATTACK_RANGE, 0, )(?:300|350)\.00',
                   r'\g<1>FF_SniperSavedRange0[udg_SovietSniper_CV]', s)
        s = re.sub(r'(UNIT_WEAPON_RF_ATTACK_RANGE, 1, )(?:300|350)\.00',
                   r'\g<1>FF_SniperSavedRange1[udg_SovietSniper_CV]', s)
        s = s.replace('SetUnitAcquireRangeBJ(udg_SovietSniper, 650.00)',
                      'SetUnitAcquireRangeBJ(udg_SovietSniper, FF_SniperSavedAcquire[udg_SovietSniper_CV])')
        return s
    return change_function(j, 'Trig_SovietSniper_Reposition_Loop_Func002A', loop)


def stage():
    cfg = json.loads((ROOT / 'tools.local.json').read_bytes())
    assert not DEST.exists(), 'Preserve previous staging; choose a new version to repeat.'
    for name in ['Build-Map.ps1', 'tools.local.json', 'tools/build_map.py',
                 'tools/map_archive.py', 'tools/Install-Wc3Map.ps1']:
        p = DEST / name
        p.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / name, p)
    manifest = {}
    for key, family in FAMILIES.items():
        source, = (Path.home() / 'Documents/Warcraft III/Maps' / family).glob('*.w3x')
        title = family + ' Sniper Balance v1'
        p = DEST / 'projects' / key
        (p / 'release').mkdir(parents=True)
        (p / 'src').mkdir()
        shutil.copyfile(source, p / 'release' / source.name)
        meta = {'map_type': family, 'release': source.name, 'sha256': sha(source.read_bytes())}
        (p / 'project.json').write_text(json.dumps(meta, indent=2))
        with Archive(cfg['stormlib'], source) as a:
            data = {n: a.read(n) for n in ['war3map.j', 'war3map.w3i', 'war3map.w3a',
                    'war3mapSkin.w3a', 'war3map.w3u', 'war3mapSkin.w3u']}
        obs = {n: Objects(b, n.endswith('w3a')) for n, b in data.items() if n.endswith(('w3a', 'w3u'))}
        abilities = obs['war3map.w3a']
        skins = obs['war3mapSkin.w3a']
        assert all(SNIPER_FAERIE not in o.idx for o in obs.values())
        assert f"'{SNIPER_FAERIE}'" not in data['war3map.j'].decode('utf8')
        for name, o in obs.items():
            if name.endswith('w3u'):
                m = o.find('H036', 'uhab', 0)
                if m:
                    kit = o.string('H036', 'uhab').split(',')
                    assert kit == ['AREW', 'A0OE', 'Afae', 'A08W']
                    o.set('H036', 'uhab', 0, 3, ','.join(SNIPER_FAERIE if x == 'Afae' else x for x in kit))
                continue
            o.clone('Afae', SNIPER_FAERIE)
            # Remove unsupported ultimate ranks in both gameplay and presentation records.
            mods = o.idx['A08W'][1]
            mods[:] = [m for m in mods if struct.unpack('<i', m[2][:4])[0] <= 3]
        def setval(uid, field, rank, ty, value, ptr=0):
            abilities.set(uid, field, rank, ty, value, ptr)
            if skins.find(uid, field, rank):
                skins.set(uid, field, rank, ty, value, ptr)
        setval('AREW', 'Owk2', 1, 2, .10, 2)
        setval('A08W', 'alev', 0, 0, 3)
        for rank in range(1, 7):
            setval('AREW', 'Owk1', rank, 2, .75, 1)
            for field in ['adur', 'ahdu']:
                setval('ARPA', field, rank, 2, 5.)
            setval('ARPA', 'amcs', rank, 0, 0)
            setval('ARPA', 'acdn', rank, 2, 0.)
            setval('ARPA', 'acas', rank, 2, 0.)
            setval(SNIPER_FAERIE, 'Fae1', rank, 0, ARMOR[rank - 1], 1)
            setval('A0OF', 'Htb1', rank, 2, 0., 1)
            setval('A0OF', 'ahdu', rank, 2, HERO_STUN[rank - 1])
            setval('A0OF', 'acdn', rank, 2, 0.)
            setval('A0OF', 'amcs', rank, 0, 0)
            for ptr in range(1, 5):
                setval('A0OE', f'Ucs{ptr}', rank, 2, 0., ptr)
            setval('A0OE', 'aare', rank, 2, 0.)
            if rank <= 3:
                for ptr in range(1, 5):
                    setval('A08W', f'Osh{ptr}', rank, 2, 0., ptr)
                setval('A08W', 'aare', rank, 2, 0.)
        def tips(uid, name, description, rows):
            # Set both records so gameplay and skin tooltips agree; no shared WTS mutation.
            for ob in [abilities, skins]:
                ob.set(uid, 'aret', 0, 3, 'Learn ' + name)
                ob.set(uid, 'arut', 0, 3, description + '|n|n' + '|n'.join(
                    f'|cff808080Level {r} -|r {row}' for r, row in enumerate(rows, 1)))
                for r, row in enumerate(rows, 1):
                    ob.set(uid, 'atp1', r, 3, f'{name} - [|cffffcc00Level {r}|r]')
                    ob.set(uid, 'aub1', r, 3, description + '|n|n' + row)
        tips('AREW', 'Reposition',
             'Fade into invisibility over 0.75 seconds. Your next attack deals bonus damage. '
             'After invisibility ends, gain attack speed and retain the movement-speed bonus for 5 seconds. '
             'Attack range is set to 700 during Reposition and restored when the bonus ends.',
             [f'|cffffff00Bonus damage:|r {BACKSTAB[i]} | |cffffff00Movement speed:|r {MOVEMENT[i]}%'
              f'|n|cffffff00Invisibility:|r {INVIS[i]} seconds | |cffffff00Attack speed:|r {ATTACK_SPEED[i]}% for 5 seconds'
              f'|n|cffffff00Mana:|r {[90,90,90,85,90,100][i]} | |cffffff00Cooldown:|r 12 seconds' for i in range(6)])
        tips('ARPA', 'Reposition', 'Bonus attack and movement speed after Reposition ends.',
             [f'Attack speed +{ATTACK_SPEED[i]}%; movement speed +{MOVEMENT[i]}%. Lasts 5 seconds.' for i in range(6)])
        tips('A0OE', 'Searing Shot',
             'Fire a bullet up to 1350 distance. On impact, damage and stun enemies within a 110 radius. '
             'The stun deals no additional damage.',
             [f'|cffffff00Damage:|r {DAMAGE[i]} | |cffffff00Hero stun:|r {HERO_STUN[i]:g} seconds'
              f' | |cffffff00Unit stun:|r {[4,2,6,7,8,10][i]} seconds'
              f'|n|cffffff00Mana:|r 90 | |cffffff00Cooldown:|r {[9,9,9,9,8,8][i]} seconds'
              ' | |cffffff00Cast range:|r 1150' for i in range(6)])
        tips('A0OF', 'Searing Shot Stun', 'Stuns the target without dealing additional damage.',
             [f'Hero stun: {v:g} seconds. Normal-unit stun: {[4,2,6,7,8,10][i]} seconds.' for i,v in enumerate(HERO_STUN)])
        tips(SNIPER_FAERIE, 'Faerie Fire', 'Reveal an enemy and reduce its armor.',
             [f'|cffffff00Armor reduction:|r {ARMOR[i]}'
              f' | |cffffff00Hero duration:|r {10+i} seconds | |cffffff00Unit duration:|r {[15,18,20,22,25,30][i]} seconds'
              f'|n|cffffff00Mana:|r {[50,50,40,40,40,40][i]} | |cffffff00Cooldown:|r {[4,4,3.5,3,2.5,2][i]} seconds'
              f' | |cffffff00Cast range:|r {[700,750,800,825,850,900][i]}' for i in range(6)])
        tips('A08W', 'Golovu Shot',
             'After aiming, fire a shot through enemies in a line. Affected enemies have their movement '
             'and attack speed reduced by 100% for 1 second.',
             [f'|cffffff00Damage:|r {[450,600,900][i]} | |cffffff00Line length:|r {[1500,1750,2000][i]}'
              f'|n|cffffff00Mana:|r {[200,225,250][i]} | |cffffff00Cooldown:|r 300 seconds'
              ' | |cffffff00Cast range:|r 1300' for i in range(3)])
        changed = {n: ob.encode() for n, ob in obs.items() if ob.encode() != data[n]}
        changed['war3map.j'] = patch_jass(data['war3map.j'].decode('utf8')).encode('utf8')
        info = data['war3map.w3i']
        assert struct.unpack('<i', info[:4])[0] in (33, 39)
        changed['war3map.w3i'] = info[:28] + title.encode() + info[info.index(0, 28):]
        for name, blob in changed.items():
            (p / 'src' / name).write_bytes(blob)
        manifest[key] = dict(source=str(source), sha256=meta['sha256'], output=title + '.w3x',
                             changed_entries=list(changed))
        print(key, json.dumps(manifest[key]))
    (HERE / 'inputs.json').write_text(json.dumps(manifest, indent=2) + '\n')


if __name__ == '__main__':
    stage()
