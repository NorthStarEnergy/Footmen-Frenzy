"""Stage and verify the isolated League Item Cleanup testers' Tiger Strike evasion change."""
import hashlib,json,shutil,struct,sys
from pathlib import Path
from map_archive import Archive,parse_object_data
from restore_rc6_item_text import dump,strings
ROOT=Path(__file__).resolve().parents[1]
STAGE=ROOT/'build/wrc6-tiger-league'
DLL=json.loads((ROOT/'tools.local.json').read_bytes())['stormlib']
CURVE=(10,20,25,30,40,50)
FAMILIES={'799x':'799X','solo':'Solo Foots'}
PINS={'799x':'b5ba6bc609f61a409dc7de951290d53d4817050265cc404c19d591dce3bf3820'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def updated(data):
    obj=parse_object_data(data,True);assert dump(obj)==data
    records=[mods for group in obj[1] for h,mods in group if h[4:8]==b'A0CT'];assert len(records)==1
    prior={}
    for m in records[0]:
        if m[0]!=b'Ocr4':continue
        rank,col,old=struct.unpack('<iif',m[2]);assert rank not in prior and col==4
        prior[rank]=round(100*old);m[2]=struct.pack('<iif',rank,col,CURVE[rank-1]/100)
    old=tuple(prior[i] for i in range(1,7));assert old in ((10,20,30,40,50,60),CURVE)
    return dump(obj),old
def run(mode):
    for n in ('Build-Map.ps1','tools.local.json','tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1'):
        target=STAGE/n;target.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(ROOT/n,target)
    for k,f in FAMILIES.items():
        src=ROOT/'build/league-item-cleanup'/(f+' League Item Cleanup.w3x');v=json.loads((src.parent/(k+'.verification.json')).read_bytes())
        assert sha(src)==v['sha256'] and (k not in PINS or PINS[k]==v['sha256'])
        project=STAGE/'projects'/k;files=project/'src';files.mkdir(parents=True,exist_ok=True)
        with Archive(DLL,src) as a:
            base=a.read('war3map.w3a');new,old=updated(base)
            if mode=='stage':
                assert old==(10,20,30,40,50,60)
                (files/'war3map.w3a').write_bytes(new);(files/'war3map.j').write_bytes(a.read('war3map.j'))
                rel=project/'release';rel.mkdir(exist_ok=True);shutil.copyfile(src,rel/src.name)
                (project/'project.json').write_text(json.dumps(dict(release=src.name,sha256=v['sha256'],map_type=f)))
            else:
                p=STAGE/'build'/k/(f+' League Tiger Strike.w3x')
                with Archive(DLL,p) as b:
                    assert b.read('war3map.w3a')==new and updated(new)==(new,CURVE)
                    known=json.loads((ROOT/f'build/port-dec06-full/projects/{k}/binaries.json').read_bytes())
                    candidates=set(a.names())|set(b.names())|{n.replace('/','\\') for n in known}|{'war3map.'+x for x in ('j','w3i','wts','w3u','w3t','wct','wtg','w3a','w3q','w3h','imp')}|{'war3mapSkin.'+x for x in ('w3u','w3t','w3a','w3q','w3h')}
                    names=set()
                    for n in candidates:
                        try:a.read(n)
                        except KeyError:continue
                        names.add(n)
                    assert len(names)>1000
                    for n in names:
                        if n!='war3map.w3a' and not n.startswith('('):assert b.read(n)==a.read(n),n
                    print(p.name,'verified all six ranks and unchanged remaining named entries',len(names),sha(p))
if __name__=='__main__':run(sys.argv[1])

