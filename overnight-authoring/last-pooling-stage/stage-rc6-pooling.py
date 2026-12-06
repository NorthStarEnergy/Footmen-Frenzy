from pathlib import Path
import sys, shutil, hashlib, json, subprocess, re, struct
r=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(r/'tools'))
import sync_799x_editor as ed
from remove_799x_item_binding import remove_binding,remove_editor_binding
from restore_799x_pool_timing import transform,editor
from map_archive import Archive
dst=r/'build/local-rc6-pooling-final'; p=dst/'projects/799x'; src=p/'src'; src.mkdir(parents=True,exist_ok=True)
ed.BUILD=dst
new='799X RC6 Pooling'
maps=Path.home()/'Documents/Warcraft III/Maps'; old='799X Open Pooling'
oldhash='5bf2c14b31acf7959c2a521d71d9620a00f5ef4c5b4e36ce12baeba99e64d0b0'
sha=lambda d:hashlib.sha256(d).hexdigest()
base=maps/'Tests/799X'/(old+'.w3x')
blob=base.read_bytes(); assert sha(blob)==oldhash and (maps/'799X'/base.name).read_bytes()==blob
for f in ['Build-Map.ps1','tools.local.json','tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1']:
    (dst/f).parent.mkdir(exist_ok=True);shutil.copyfile(r/f,dst/f)
with Archive(ed.CFG['stormlib'],base) as a:
    j=transform(a.read('war3map.j'))
    title=b'call SetMapName("'+old.encode()+b'")'
    assert j.count(title)==1
    j=j.replace(title,title.replace(old.encode(),new.encode()))
    w=editor(a.read('war3map.wct')); header,records=ed.unpack(w)
    assert old.encode() in header
    h2=header.replace(old.encode(),new.encode()); w=w.replace(header+b'\0',h2+b'\0',1)
    wtg=a.read('war3map.wtg');assert wtg.count(header+b'\0')==1
    wtg=wtg.replace(header+b'\0',h2+b'\0')
    wi=a.read('war3map.w3i');assert wi[28:wi.index(0,28)]==old.encode()
    wi=wi[:28]+new.encode()+wi[wi.index(0,28):]
    for n,d in [('war3map.j',j),('war3map.wct',w),('war3map.wtg',wtg),('war3map.w3i',wi)]: (src/n).write_bytes(d)
    assert ed.functions(records[1])==ed.functions(ed.editor_records(j.decode())[1])
    assert ed.save_model(j.decode(),records)
    assert b'GetItemUserData' not in j and b'SetItemUserData' not in j
report=ed.compiler_test(j.decode(),records)
(p/'release').mkdir(exist_ok=True);(p/'release'/base.name).write_bytes(blob)
(p/'project.json').write_text(json.dumps(dict(map_type='799X',release=base.name,sha256=oldhash)))
(dst/'editor-verification.json').write_text(json.dumps(report,indent=2))
print(report)
