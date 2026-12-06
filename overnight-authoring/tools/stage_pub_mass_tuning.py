"""Stage the level-five tuning against the exact installed Pub Milestones release."""
import hashlib,json,shutil,itertools,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
from map_archive import Archive
name='799X Pub Mass Tuning'
base=root/'build/pub-milestone-test/build/799x/799X Pub Milestones.w3x'
sha=hashlib.sha256(base.read_bytes()).hexdigest()
assert sha=='bdb33d8930fa1c1badd5eb6302055c0ae5c87712bd368e77eee3c50d5513f720'
stage=root/'build/pub-mass-tuning'
project=stage/'projects/799x'
src=project/'src'
src.mkdir(parents=True,exist_ok=True)
(project/'release').mkdir(exist_ok=True)
shutil.copy2(base,project/'release'/base.name)
for n in ['Build-Map.ps1','tools.local.json','tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1']:
    (stage/n).parent.mkdir(exist_ok=True)
    shutil.copy2(root/n,stage/n)
(project/'project.json').write_text(json.dumps(dict(map_type='799X',release=base.name,sha256=sha)))
with Archive(json.loads((stage/'tools.local.json').read_text())['stormlib'],base) as a:
    j=a.read('war3map.j').decode()
    h=a.read('war3map.w3i')
pat=r'(?ms)^function P67_HeroRate .*?^endfunction'
old=re.search(pat,j)[0]
new=old.replace('    return 100.00','    if level == 5 and not P67_FirstColo then\n        return 150.00\n    endif\n    return 100.00')
assert old!=new
j=j.replace(old,new).replace('Bonuses never stack.','Level 5 earns 150% before wave one. Bonuses never stack.').replace('799X Pub Milestones',name)
(src/'war3map.j').write_bytes(j.encode())
(src/'war3map.w3i').write_bytes(h[:28]+name.encode()+h[h.index(0,28):])
# Evaluate the emitted JASS rate branches for all milestone states.
gates=re.findall(r'    if ([^\n]+) then\n        return (\d+)\.00',new)
assert len(gates)==3
for flags in itertools.product([False,True],repeat=5):
    state=dict(zip(['P67_Reached4','P67_Reached6','P67_FirstColo','FF_XP13','FF_XP16'],flags))
    cap=max([0]+[c for c,b in zip([4,5,7,10,13],flags) if b])
    for level in range(1,19):
        for penalty in [False,True]:
            env=dict(state,level=level)
            got=next((int(rate) for cond,rate in gates if (penalty if 'udg_maphack' in cond else eval(cond,{'__builtins__':{}},env))),100)
            assert got==(25 if penalty else 200 if level<cap else 150 if level==5 and not flags[2] else 100)
