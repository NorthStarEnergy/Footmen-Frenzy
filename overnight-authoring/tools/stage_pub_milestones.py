"""Stage the 799X Pub milestone test from the verified Akama and Summons build."""
from pathlib import Path
import sys,re,json,hashlib,shutil
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
from map_archive import Archive
base=ROOT/'build/summon-rank-audit/build/799x/799X Akama and Summons.w3x'
digest=hashlib.sha256(base.read_bytes()).hexdigest()
assert digest=='3d752b24cd1e35bc1d16801d0c396d8bbd59f325bd5376037f4d5882544a6a61'
stage=ROOT/'build/pub-milestone-test'
proj=stage/'projects/799x'
src=proj/'src'
src.mkdir(parents=True,exist_ok=True)
(proj/'release').mkdir(exist_ok=True)
shutil.copy2(base,proj/'release'/base.name)
for name in ['tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1','Build-Map.ps1','tools.local.json']:
    (stage/name).parent.mkdir(exist_ok=True)
    shutil.copy2(ROOT/name,stage/name)
(proj/'project.json').write_text(json.dumps(dict(map_type='799X',release=base.name,sha256=digest)))
with Archive(json.loads((stage/'tools.local.json').read_text())['stormlib'],base) as a:
    j=a.read('war3map.j').decode().replace('\r','')
    h=a.read('war3map.w3i')
title=b'799X Pub Milestones'
(src/'war3map.w3i').write_bytes(h[:28]+title+h[h.index(0,28):])
def sub(pattern,to):
    global j
    j,n=re.subn(pattern,to,j,flags=re.M|re.S)
    assert n==1,pattern
def fn(name,body=''):
    sub('^function '+name+r' .*?^endfunction',body)
for n in ['P67_Rate','P78_Rate','P79_NextTarget','P79_TeamReached','P79_TeamPresent','P79_FieldAhead','P79_Refresh','P79_Extra','P79_Pay','P79_OnDeath','P79_Tag','FF_ColoBaseXP','C77_ApplyColoLevel','C77_ColoLevel']:fn(n)
j=re.sub(r'^ +call (?:P79_(?:Refresh|OnDeath|Tag)|C77_ApplyColoLevel)\(.*?\)\n','',j,flags=re.M)
j=j.replace('boolean P78_Reached10 = false','boolean FF_XP13 = false\nboolean FF_XP16 = false')
fn('P67_HeroRate',"""function P67_HeroRate takes unit u returns real
    local integer level = GetHeroLevel(u)
    if udg_maphack[GetPlayerId(GetOwningPlayer(u)) + 1] then
        return 25.00
    endif
    if (P67_Reached4 and level < 4) or (P67_Reached6 and level < 5) or (P67_FirstColo and level < 7) or (FF_XP13 and level < 10) or (FF_XP16 and level < 13) then
        return 200.00
    endif
    return 100.00
endfunction""")
j=j.replace('if GetHeroLevel(u) >= 4 then','if udg_mass_active and GetHeroLevel(u) >= 4 then').replace('if GetHeroLevel(u) >= 6 then\n                set P67_Reached6','if udg_mass_active and GetHeroLevel(u) >= 6 then\n                set P67_Reached6')
sub(r'if GetHeroLevel\(u\) >= 10 and not P78_Reached10 then.*?endif','if GetHeroLevel(u) >= 13 then\n                set FF_XP13 = true\n            endif\n            if GetHeroLevel(u) >= 16 then\n                set FF_XP16 = true\n            endif')
sub(r'FF_ColoBaseXP\(victim, (I2R\(P80_BaseXP\(.*?\)\)\))\)\n    if FF_IsTierOne.*?endif',r'\1')
j=j.replace(' * P80_Factor(hero, victim)','').replace(' * P67_HeroRate(u) * 0.01 * P80_Factor(u, victim)',' * (1.00 - 0.75 * I2R(0))')
j=j.replace(' * (1.00 - 0.75 * I2R(0))','')
j=j.replace('    set total = P67_Remainder[pn] + amount','    if not IsUnitAliveBJ(u) or GetHeroLevel(u) >= 18 or IsSuspendedXP(u) then\n        return\n    endif\n    if udg_maphack[pn] then\n        set amount = amount * 0.25\n    endif\n    set total = P67_Remainder[pn] + amount')
j=j.replace('    if not P67_Enabled() then\n        call DisableTrigger(gg_trg_Foot_Exp_system)\n    endif','    call DisableTrigger(gg_trg_Foot_Exp_system)')
sub(r'        if P67_Enabled\(\) and P67_FirstColo then\s+set udg_exp_sys_level_Foot=7\s+endif','')
sub(r'(?<=\|r )Earn boosted kill XP.*?(?="\))','Double kill XP below 4 when Mass reaches 4, below 5 when Mass reaches 6, below 7 from wave one, below 10 when anyone reaches 13, and below 13 when anyone reaches 16. Bonuses never stack.')
j=j.replace('set P79_Table = InitHashtable()','// No separate wave XP payouts.')
j=j.replace('799X Akama and Summons','799X Pub Milestones')
(src/'war3map.j').write_bytes(j.encode())
# Remove retired state; the fractional-level helpers still serve gold bounties.
j=re.sub(r'^(?:constant (?:real|integer) (?:P78_|P79_|P67_(?:POST7|CATCHUP|APPROACH6))|(?:timer|hashtable|unit array|integer array|boolean array|real array) P79_).*\n','',j,flags=re.M)
fn('P67_MassFinished')
j=j.replace('    call P67_MassFinished()\n','').replace('boolean P67_MassEnded = false\n','')
# Exercise the actual emitted gate expression across all 32 latch combinations.
import itertools
gate=re.search(r'    if (\(P67_Reached4 and level .*?) then',j)[1]
names=['P67_Reached4','P67_Reached6','P67_FirstColo','FF_XP13','FF_XP16']
for flags in itertools.product([False,True], repeat=5):
    cap=max([0]+[c for c,b in zip([4,5,7,10,13],flags) if b])
    for level in range(1,19):
        assert eval(gate,{'__builtins__':{}},dict(zip(names,flags),level=level)) == (level<cap)
for token in ['P79_Pay','P79_Tag','P78_Rate','C77_ApplyColoLevel','baseXP - 10','P80_Factor(hero, victim)']:
    assert token not in j
assert ' / I2R(count)' in j and 'baseXP * P67_HeroRate(hero) * 0.01' in j
assert abs(340*2/3-226.666667)<0.00001
(src/'war3map.j').write_bytes(j.encode())
