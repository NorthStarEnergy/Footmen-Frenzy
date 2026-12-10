"""Stage the on-hit armor and common turnaround footprint on the installed Blade Rework maps."""
from pathlib import Path
import json
import re
import shutil
import struct
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'blade-kingdoms'))
from prepare import ROOT, Archive, config, dump, maps, parse, record, sha, transform

stage = ROOT/'build/blade-contact'
old_blade = (HERE.parent/'blade-kingdoms/blade.j').read_text().strip()

def revised_blade():
    s = old_blade.replace('    local group scan=CreateGroup()\n    local unit target\n','')
    start = s.index('    call GroupEnumUnitsInRange')
    end = s.index('    if finish or',start)
    s = s[:start]+"""    call BladeHitArea(k,caster,x,y,hit)
    if step==49 then
        // Sample the return at the exact turnaround before the blade moves inward.
        call BladeHitArea(k,caster,x,y,LoadGroupHandle(BladeState,k,6))
    endif
"""+s[end:]
    s = s.replace('    set scan=null\n','')
    s = re.sub(r"^    local integer armor=.*\n|^        set armor=.*\n",'',s,flags=re.M)
    s = s.replace('    call UnitAddAbility(blade,armor)','    call SaveInteger(BladeState,k,8,level)')
    return (HERE/'contact.j').read_text().strip()+'\n\n'+s

def patch_script(s):
    assert s.count(old_blade)==1
    return s.replace(old_blade,revised_blade())

def armor_objects(raw,skin):
    obj=parse(raw,True)
    assert dump(obj)==raw
    occupied={ids[4:8] for data in (obj,parse(skin,True)) for table in data[1] for ids,_ in table}
    for rank in range(1,7):
        uid=f'BSr{rank}'.encode()
        assert uid not in occupied
        def mod(field,kind,level,ptr,value):
            payload=value+b'\0' if kind==3 else struct.pack('<i',value)
            return [field,kind,struct.pack('<ii',level,ptr)+payload,uid]
        head=b'AId1'+uid
        if struct.unpack('<i',obj[0])[0]>=3:
            head+=struct.pack('<ii',1,0)
        obj[1][1].append((head,[
            mod(b'anam',3,0,0,f'Blade armor reduction {rank}'.encode()),
            mod(b'Idef',0,1,1,-rank),
            mod(b'alev',0,0,0,1),
            mod(b'aher',0,0,0,0),
            mod(b'areq',3,0,0,b'')]))
    return dump(obj)

def prepare(k):
    meta=json.loads((ROOT/'projects'/k/'project.json').read_text())
    parent,=(maps/'Tests'/meta['map_type']).glob('*.w3x')
    prev,=(ROOT/'build/blade-kingdoms/final/build'/k).glob('*.verification.json')
    assert json.loads(prev.read_text())['sha256']==sha(parent.read_bytes())
    title=parent.stem.replace('rc50','rc51').replace('RC21','RC22').replace('v90','v91').replace('Blade Rework','Blade Contact')
    folder=stage/'projects'/k
    (folder/'release').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(parent,folder/'release'/parent.name)
    meta.update(release=parent.name,sha256=sha(parent.read_bytes()))
    old,new=parent.stem.encode(),title.encode()
    with Archive(config['stormlib'],parent) as a:
        wts=a.read('war3map.wts')
        tip=b'Nearby enemies lose armor.'
        assert tip in wts
        files={'war3map.j':transform(a.read('war3map.j'),patch_script).replace(old,new),
               'war3map.w3a':armor_objects(a.read('war3map.w3a'),a.read('war3mapSkin.w3a')),
               'war3map.wts':wts.replace(old,new).replace(tip,b'Each hit reduces armor for 3 seconds and refreshes the duration. The turnaround can hit twice.'),
               'war3map.w3i':a.read('war3map.w3i').replace(old,new)}
        if k=='799x':
            name=r'source_roundtrip\FF_Runtime.j'
            before=a.read(name)
            after=transform(before,patch_script)
            wct=a.read('war3map.wct')
            assert wct.count(record(before))==1
            files[name]=after
            files['war3map.wct']=wct.replace(record(before),record(after))
            manifest=json.loads(a.read('FF_SOURCE_MANIFEST.json'))
            manifest.update(runtime_sha256=sha(after),runtime_functions=len(re.findall(rb'(?m)^function ',after)),
                            compiled_source_sha256=sha(files['war3map.j']),revision=title,
                            source_map_sha256=meta['sha256'],engine_playtest=False)
            files['FF_SOURCE_MANIFEST.json']=json.dumps(manifest,indent=2).encode()
        if k=='ffa':
            wct=a.read('war3map.wct')
            i=wct.index(0,4)+1
            n=struct.unpack_from('<I',wct,i)[0]
            before=wct[i+4:i+3+n]
            assert wct.count(record(before))==1
            files['war3map.wct']=wct.replace(record(before),record(transform(before,patch_script)))
    for name,payload in files.items():
        dest=folder/'src'/name
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(payload)
    meta['source_payloads']=len(files)
    (folder/'project.json').write_text(json.dumps(meta,indent=2))
    print(title)

if __name__=='__main__':
    for n in ['Build-Map.ps1','tools.local.json','tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1']:
        dest=stage/n
        dest.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/n,dest)
    for k in ['799x','solo','ffa']:
        prepare(k)
