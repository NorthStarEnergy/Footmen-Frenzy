"""Build or inspect a tooltip-only update to the three installed test maps.

Use the repository's stock-data cache, StormLib and pjass. Install verified
outputs with tools/Install-Wc3Map.ps1. Never modify a predecessor in place.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import sys
import zipfile

import descriptions as text
ROOT=Path(__file__).resolve().parents[3]
sys.path[:0]=[str(ROOT/'tools'),str(ROOT/'projects/shared/hero-balance-set-5')]
from wiki.atlas import slk,ini
from build import Objects
from map_archive import Archive
import build_map

FAMILIES={'799x':'799X','solo':'Solo Foots','ffa':'FFA Foots'}
SHA=lambda b:hashlib.sha256(b).hexdigest()
WTS=re.compile(rb'STRING\s+(\d+)[^{]*\{\r?\n([\s\S]*?)\r?\n\}')
def func(j,key):
    return j.split('function '+key+' takes',1)[1].split('endfunction',1)[0]

class Map:
    def __init__(self,a):
        self.j=a.read('war3map.j').decode()
        self.wts=a.read('war3map.wts')
        self.strings={int(m[1]):m[2].decode('utf8','replace') for m in WTS.finditer(self.wts)}
        self.parent={}
        self.obj={}
        self.stock={}
        self.meta={}
        self.layers={}
        with zipfile.ZipFile(ROOT/'build/wiki-game-data.zip') as z:
            files=sorted({s.split('/',1)[1] for s in z.namelist() if '/units/' in s})
            for layer in ('base','custom_v1','enUS','map'):
                for f in files:
                    if not f.startswith('units/'):continue
                    try:b=a.read(f.replace('/','\\')) if layer=='map' else z.read(layer+'/'+f)
                    except KeyError:continue
                    if f.endswith('metadata.slk'):
                        self.meta.update(slk(b))
                        continue
                    rows=slk(b) if f.endswith('.slk') else ini(b) if f.endswith('.txt') else {}
                    for id,row in rows.items():
                        if len(id)==4:self.stock.setdefault(id,{}).update({k.lower():v for k,v in row.items() if v not in ('_','-')})
        for ext in ('w3u','w3a'):
            for pre in ('war3map','war3mapSkin'):
                file=pre+'.'+ext
                o=Objects(a.read(file),ext=='w3a')
                self.layers[file]=o
                for id,(h,mods) in o.idx.items():
                    self.parent[id]=h[:4].decode()
                    row=self.obj.setdefault(id,{})
                    for key,ty,v,_ in mods:
                        n=0
                        if o.ext:n,v=int.from_bytes(v[:4],'little'),v[8:]
                        val=v[:-1].decode('utf8','replace') if ty==3 else struct.unpack('<i' if ty==0 else '<f',v)[0]
                        if ty==3 and re.fullmatch(r'TRIGSTR_\d+',val):val=self.strings.get(int(val[8:]),val)
                        row[key.decode(),n]=val

    def val(self,id,f,n=0):
        if (f,n) in self.obj.get(id,{}):return self.obj[id][f,n]
        row=self.stock.get(self.parent.get(id,id),{})
        m=self.meta.get(f,{})
        key=m.get('field','').lower()
        if key=='data':key+='abcdefghi'[int(m['data'])-1]
        v=row.get(key+(str(n) if n else ''),row.get(key))
        if v is None:return
        try:return float(v) if '.' in v else int(v)
        except ValueError:return v

    def name(self,id):return text.plain(self.val(id,'anam') or self.val(id,'unam') or id).strip().strip('"')
    def kit(self,u):return self.val(u,'uhab').split(',')

def plan(d,k):
    deny=set(re.findall(r"'(....)'",func(d.j,'MF_HeroDisabled' if k=='799x' else 'SoloFootsIsNoMuteHeroType')))
    count=max(map(int,re.findall(r'set udg_total_hero_count=(\d+)',d.j)))
    heroes={u:int(i) for i,u in re.findall(r"set udg_hero_type\[(\d+)\]='(....)'",d.j)
            if int(i)<=count and u not in deny and u!='E00Z'}
    assert len(heroes)==88 and 'HTf1' not in heroes
    stats={}
    for f,i,v in re.findall(r'set udg_hero_((?:STR|AGI|INT)_(?:base|inc))\[(\d+)\]\s*=\s*([\d.]+)',d.j):
        stats.setdefault(int(i),{})[f]=float(v)
    for f,i,source in re.findall(r'set udg_hero_((?:STR|AGI|INT)_(?:base|inc))\[(\d+)\]\s*=\s*udg_hero_\1\[(\d+)\]',d.j):
        stats[int(i)][f]=stats[int(source)][f]
    spells=sorted({a for u in heroes for a in d.kit(u)})
    tips={(u,'utub',0):text.pick(d,u,stats[i]) for u,i in heroes.items()}
    overrides={}
    for a,s,n in re.findall(r'''BlzSetAbilityExtendedTooltip\('(.{4})', "(.*?)", (\d+)\)''',d.j):
        if a in spells: overrides.setdefault(a,{})[int(n)+1]=s.replace('\\"','"')
    for a in spells:
        result=text.render(d,a)
        if a in overrides:
            assert not result and len(overrides[a])==d.val(a,'alev')
        if result:
            learn,cast=result
            tips[a,'arut',0]=learn
            tips.update({(a,'aub1',i):v for i,v in enumerate(cast,1)})
        for n in range(2,d.val(a,'alev')+1):
            row=d.val(a,'atp1',n)
            if isinstance(row,str) and ',' not in row and re.search(r'Level 1\b',row):
                tips[a,'atp1',n]=re.sub(r'Level 1\b','Level '+str(n),row)
    assert len(spells)==293 and sum(d.val(a,'alev') for a in spells)==1542
    assert all(v and len(v.encode())<1024 and not re.search(r'TRIGSTR|None|<\w{4},|\{|\}',v) for v in tips.values())
    return heroes,spells,tips,overrides

def patch(d,tips):
    # New strings avoid redirecting any original ID shared with an unrelated
    # pick or spell. Both original and skin versions resolve to the same text.
    rows=[]
    files=set()
    cache={}
    ix=max(d.strings)
    for (id,f,n),msg in sorted(tips.items()):
        ext='w3u' if f=='utub' else 'w3a'
        owners=[k for k,o in d.layers.items() if k.endswith(ext) and o.find(id,f,n)]
        assert owners,(id,f,n)
        if msg not in cache:
            ix+=1
            cache[msg]='TRIGSTR_'+str(ix)
            rows.append(('\r\nSTRING %d\r\n{\r\n%s\r\n}\r\n'%(ix,msg)).encode())
        for k in owners:
            d.layers[k].set(id,f,n,3,cache[msg])
            files.add(k)
    return {'war3map.wts':d.wts+b''.join(rows),**{f:d.layers[f].encode() for f in files}}

def stage(dst,k,dll,base,check):
    title=FAMILIES[k]+' Hero Tooltips'
    with Archive(dll,base) as a:
        d=Map(a)
        heroes,spells,tips,overrides=plan(d,k)
        edited=sum(f=='arut' for _,f,n in tips)
        print(k,base.name, len(heroes),'picks,',edited,'spell descriptions,',
              sum(f=='aub1' for _,f,n in tips),'rank texts and',sum(f=='atp1' for _,f,n in tips),'button labels')
        data=patch(d,tips)
        if check:return tips
        # The display name is the only JASS change.
        j,num=re.subn(r'call SetMapName\("[^"\r\n]*"\)',f'call SetMapName("{title}")',d.j)
        assert num==1
        info=a.read('war3map.w3i')
        data.update({'war3map.j':j.encode(),'war3map.w3i':info[:28]+title.encode()+info[info.index(0,28):]})
    path=dst/'projects'/k
    (path/'src').mkdir(parents=True,exist_ok=True)
    (path/'release').mkdir(exist_ok=True)
    rel=path/'release'/base.name
    shutil.copy2(base,rel)
    (path/'project.json').write_text(json.dumps(dict(map_type=FAMILIES[k],sha256=SHA(rel.read_bytes()),release=rel.name)))
    for f,b in data.items():(path/'src'/f).write_bytes(b)
    build_map.build(k,title+'.w3x',False)
    packed=dst/'build'/k/(title+'.w3x')
    with Archive(dll,packed) as a:
        e=Map(a)
        assert e.j==j and e.parent==d.parent and e.stock==d.stock
        for id,fields in d.obj.items():
            assert fields.keys()==e.obj[id].keys()
            for (f,n),v in fields.items():assert e.obj[id][f,n]==tips.get((id,f,n),v),(id,f,n)
        assert all(e.val(*key)==val for key,val in tips.items())
        ranktext={id:[overrides.get(id,{}).get(n,e.val(id,'aub1',n)) for n in range(1,e.val(id,'alev')+1)] for id in spells}
        report={'map':packed.name,'sha256':SHA(packed.read_bytes()),'heroes':{u:e.kit(u) for u in heroes},
                'picks':{u:e.val(u,'utub') for u in heroes},'titles':{id:e.name(id) for id in spells},
                'ranks':ranktext,'rewritten':[a for a in spells if (a,'arut',0) in tips],
                'runtime':list(overrides)}
        (path/'checked.json').write_text(json.dumps(report,ensure_ascii=False),encoding='utf8')
    return tips

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--check',action='store_true')
    args.add_argument('--dest',default='roster-checked')
    opt=args.parse_args()
    dst=ROOT/'build'/opt.dest
    dst.mkdir(exist_ok=True)
    shutil.copyfile(ROOT/'tools.local.json',dst/'tools.local.json')
    build_map.ROOT=dst
    dll=json.loads((dst/'tools.local.json').read_bytes())['stormlib']
    ref=None
    for k,fam in FAMILIES.items():
        base,=(Path.home()/'Documents/Warcraft III/Maps/Tests'/fam).glob('*.w3x')
        tips=stage(dst,k,dll,base,opt.check)
        if ref is not None:
            assert ref.keys()==tips.keys()
            print('Map-specific text differences',[(x,ref[x][:60],tips[x][:60]) for x in ref if ref[x]!=tips[x]][:10])
        else:ref=tips
