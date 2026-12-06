"""Restore the verified RC57 Witch Doctor kit, keeping the active recipient map as the archive.
Build or verify with: ward.py FAMILY PATH_TO_CURRENT PATH_TO_RC57 [--verify]
"""
from pathlib import Path
import sys,json,re,struct,shutil,hashlib,subprocess,math,argparse
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT/'tools'),str(HERE.parent/'hero-balance-set-5')]
from build import Objects
from map_archive import Archive
from build_map import client_header,verify_witch_doctor
from restore_rc6_item_text import strings
families={'799x':'799X','solo':'Solo Foots','ffa':'FFA Foots'}
inputs={'799x':'89c7849505bef8e01122b687eaec685f2a931e922280da32f940245b5fe79965','solo':'a445cf63e719b15f261d57c127990b4267f16990eb8f26b5031f1d11f497bcec','ffa':'9907af61e02e2f19474dac9b101e5fcc136153a8619890cdcf47bd83c1b30c28'}
donorhash='2709b4152db9c18c3d56cf99405e4fb71a746d68c8fef6735d1c3a05d22d45d3'
hashof=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
files=['war3map.w3a','war3mapSkin.w3a','war3map.w3u','war3mapSkin.w3u']
readobj=lambda a:{n:Objects(a.read(n),n.endswith('a')) for n in files}
spells={'A0M2':'Aw7h','AWsZ':'Aw7z','AWsX':'Aw7x'}
units={'osp1':'ow71','ows2':'ow72','ows3':'ow73','ows4':'ow74','oeye':'ow7e',**{f'owh{n}':f'oh7{n}' for n in range(1,7)}}
auras={f'Awh{n}':f'Ah7{n}' for n in range(1,7)}
mapping={**spells,**units,**auras}
rx=re.compile(r'(?<![A-Za-z0-9_])('+'|'.join(mapping)+r')(?![A-Za-z0-9_])')
ranks=range(1,7)
rate=[1,1.5,3,3.8,4.5,5];tier=[1,1,2,3,4,4];count=[2,3,2,3,3,4];hits=['26-28','51-56','61-65','71-76']
stats={'Aw7h':('Healing Ward','C','E',2,[15,17,20,25,30,35],[11,10,9,8,7,7],[75]*6,[500,500,550,600,650,700]),'Aw7z':('Serpent Ward','Z','Q',0,[20,22.5,25,25,25,30],[11,10,9,8,7,6],[75]*6,[500,525,550,575,600,650]),'Aw7x':('Sentry Ward','X','W',1,[10,12,15,20,25,30],[30,25,20,18,15,10],[75,75,60,60,50,45],[400,400,500,600,650,700]),'ANtm':('Transmute','V','R',3,[0]*3,[145,130,120],[175,200,225],[450]*3)}
kit=','.join([*spells.values(),'ANtm'])
def desc(id,k):
    n,cast,learn,slot,dur,cd,mp,reach=stats[id]
    if id=='Aw7h':text=f'Places a ward that heals nearby friendly and neutral organic units for {rate[k]:g}% of their maximum HP per second within 500 range.'
    elif id=='Aw7z':text=f'Summons {count[k]} stationary, spell-immune Serpent Wards. Each deals {hits[tier[k]-1]} piercing damage per attack.'+(' Attacks apply Slow Poison.' if tier[k]>1 else '')
    elif id=='Aw7x':text='Places an invisible, stationary Sentry Ward with True Sight and 600 day and night vision.'
    else:text=f'Turns an eligible enemy or neutral non-hero unit into gold at {120+5*k}% of its gold cost. Maximum creep level {6+k}.'
    return text+(f'|nLasts {dur[k]:g} seconds.' if dur[k] else '')+f'|nMana {mp[k]}   Cooldown {cd[k]:g}s   Cast range {reach[k]}'
def learntext(id):
    n,cast,learn,slot,dur,cd,mp,reach=stats[id]
    def show(x):return str(x[0]) if len(set(x))==1 else ' / '.join(f'{v:g}' for v in x)
    head={'Aw7h':'Heals friendly and neutral organic units within 500 range.|nMaximum HP restored per second (%) '+show(rate),'Aw7z':'Summons stationary, spell-immune attacking wards.|nWard count '+show(count)+'|nPiercing damage per hit '+' / '.join(hits[t-1] for t in tier)+'|nRanks 3-6 also apply Slow Poison.','Aw7x':'Places an invisible ward with True Sight and 600 day and night vision.','ANtm':'Turns an eligible enemy or neutral non-hero unit into gold.|nGold cost returned (%) 120 / 125 / 130|nMaximum creep level 6 / 7 / 8'}[id]
    return head+('|nDuration (s) '+show(dur) if any(dur) else '')+'|nMana '+show(mp)+'|nCooldown (s) '+show(cd)+'|nCast range '+show(reach)
def val(o,id,field,lv=0):
    m=o.find(id,field,lv)
    if not m:return None
    v=m[2][8 if o.ext else 0:]
    return v[:-1].decode() if m[1]==3 else struct.unpack('<i' if m[1]==0 else '<f',v)[0]
def expand(v,w):
    if isinstance(v,str) and re.fullmatch('TRIGSTR_[0-9]+',v):return w[int(v[8:])].decode()
    return v
def main(k,p,ref,check):
    assert hashof(p)==inputs[k] and hashof(ref)==donorhash
    title=f'{families[k]} Witch Doctor Ward Kit'
    cfg=json.loads((ROOT/'tools.local.json').read_bytes());op=lambda p,w=False:Archive(cfg['stormlib'],p,w)
    dst=ROOT/'build'/'witch-doctor-ward-kit'/k;dst.mkdir(parents=True,exist_ok=True)
    out=dst/(title+'.w3x')
    with op(p) as old, op(ref) as src:
        before=readobj(old); original={n:o.encode() for n,o in before.items()};D=readobj(src)
        wts=old.read('war3map.wts');sw=strings(src.read('war3map.wts'));tw=strings(wts);nextid=max(tw)+1
        rawj=old.read('war3map.j')
        newj,num=re.subn(rb'call SetMapName\("[^\r\n"]*"\)',lambda _:b'call SetMapName("'+title.encode()+b'")',rawj);assert num==1
        def intern(s):
            nonlocal nextid,wts
            idx=nextid;nextid+=1
            wts+=b'\r\nSTRING '+str(idx).encode()+b'\r\n{\r\n'+s.replace('\r\n','\n').replace('\n','\r\n').encode()+b'\r\n}\r\n'
            return 'TRIGSTR_'+str(idx)
        assert all(not any(i in o.idx for o in before.values()) and ("'"+i+"'").encode() not in rawj for i in mapping.values())
        if check:
            report=json.loads(out.with_suffix('.verification.json').read_bytes());assert hashof(out)==report['sha256']
            with op(out) as a:
                V=readobj(a);w=strings(a.read('war3map.wts'));A,B,U,S=V.values()
                verify_witch_doctor(a.read)
                assert U.string('H04Y','uhab')==kit
                for id,(name,cast,learn,slot,dur,cd,cost,reach) in stats.items():
                    assert expand(B.string(id,'arut'),w)==learntext(id)
                    assert name in expand(B.string(id,'aret'),w) and f'({learn})' in expand(B.string(id,'aret'),w)
                    assert expand(B.string(id,'ahky'),w)==cast and expand(B.string(id,'arhk'),w)==learn
                    for i in range(1,len(cd)+1):
                        assert expand(B.string(id,'atp1',i),w)==f'{name} ({cast}) - Level {i}'
                        assert expand(B.string(id,'aub1',i),w)==desc(id,i-1)
                        if id=='ANtm':continue
                        assert [val(A,id,f,i) for f in ('adur','ahdu','acdn','amcs','aran')]==[dur[i-1],dur[i-1],cd[i-1],cost[i-1],reach[i-1]]
                for i in ranks:
                    h=val(A,'Aw7h','hwdu',i);aura=val(U,h,'uabi');assert aura==val(S,h,'uabs') and math.isclose(val(A,aura,'Oar1',1)*100,rate[i-1],abs_tol=0.0001) and val(A,aura,'Oar2',1)==1 and val(A,aura,'aare',1)==500
                    u=val(A,'Aw7z','Hwe1',i);assert val(A,'Aw7z','Hwe2',i)==count[i-1]
                    base,dice,sides=[val(U,u,f) for f in ('ua1b','ua1d','ua1s')]
                    assert f'{base+dice}-{base+dice*sides}'==hits[tier[i-1]-1]
                    assert 'ACmi' in val(U,u,'uabi').split(',') and val(S,u,'uabs')==val(U,u,'uabi')
                    eye=val(A,'Aw7x','hwdu',i);assert {'Adt1','Aeth'}<=set(val(U,eye,'uabi').split(','))
                    assert val(U,eye,'usid')==val(U,eye,'usin')==600
                assert expand(S.string('H04Y','utub'),w)==hero_tip
                for n,o in V.items():
                    initial=before[n]
                    for uid,record in initial.idx.items():
                        if uid=='H04Y' and n.endswith('u') or uid=='ANtm' and n=='war3mapSkin.w3a':continue
                        assert o.idx[uid]==record,(n,uid)
                assert newj==a.read('war3map.j')
            print(k,'verified 21 cast descriptions, four learn descriptions, tavern tooltip, summoned units and ability loadout.');return
        for n,O in before.items():
            for oldid,newid in mapping.items():
                if oldid not in D[n].idx:continue
                header,mods=D[n].idx[oldid];newmods=[]
                for f,t,v,suffix in mods:
                    if t==3:
                        prefix=v[:8] if O.ext else b'';inp=v[len(prefix):-1].decode();s=rx.sub(lambda m:mapping[m[0]],expand(inp,sw))
                        v=prefix+(intern(s) if inp.startswith('TRIGSTR_') else s).encode()+b'\0'
                    newmods.append([f,t,v,newid.encode() if suffix==oldid.encode() else suffix])
                rec=(header[:4]+newid.encode()+header[8:],newmods);O.groups[1].append(rec);O.idx[newid]=rec
        A,B,U,S=before.values()
        assert U.string('H04Y','uhab')=='A0LI,A0M2,A0KW,ANtm'
        U.set('H04Y','uhab',0,3,kit);S.set('H04Y','utub',0,3,intern(hero_tip))
        for id,(name,cast,learn,slot,dur,cd,cost,reach) in stats.items():
            B.set(id,'aret',0,3,intern(f'Learn {name} ({learn}) - Level %d'))
            B.set(id,'arut',0,3,intern(learntext(id)))
            for i in range(1,len(cd)+1):
                B.set(id,'atp1',i,3,intern(f'{name} ({cast}) - Level {i}'))
                B.set(id,'aub1',i,3,intern(desc(id,i-1)))
                if id=='ANtm':continue
                for f,typ,v in [('adur',2,dur[i-1]),('ahdu',2,dur[i-1]),('acdn',2,cd[i-1]),('amcs',0,cost[i-1]),('aran',2,reach[i-1])]:A.set(id,f,i,typ,v)
        for i in ranks:
            si=tier[i-1];u=f'ow7{si}'
            base,dice,sides=[25,50,60,70][si-1],1,[3,6,5,6][si-1]
            for f,v in [('ua1b',base),('ua1d',dice),('ua1s',sides)]:U.set(u,f,0,0,v)
            us=['ACmi','A0IF,ACmi','A0IX,ACmi','A0IY,ACmi'][si-1]
            U.set(u,'uabi',0,3,us);S.set(u,'uabs',0,3,us)
        # Sentry ward data includes the same invisible/detector list in both object layers.
        S.set('ow7e','uabs',0,3,U.string('ow7e','uabi'))
        for f in ('usid','usin'):U.set('ow7e',f,0,0,600)
        info=old.read('war3map.w3i');info=info[:28]+title.encode()+info[info.index(0,28):]
        data={n:o.encode() for n,o in before.items()};data.update({'war3map.w3i':info,'war3map.wts':wts,'war3map.j':newj})
        head,wrapped=client_header(k,info,wts,p)
        entries=set(old.names())|{str(f.relative_to(ROOT/'projects'/k/'src')) for f in (ROOT/'projects'/k/'src').rglob('*') if f.is_file()}
    for n,b in data.items():(dst/n).write_bytes(b)
    result=subprocess.run([cfg['pjass'],cfg['common_j'],cfg['blizzard_j'],str(dst/'war3map.j')],capture_output=True)
    (dst/'compile.log').write_bytes(result.stdout+result.stderr)
    assert result.returncode==0,'JASS failed; see compile.log'
    temp=dst/'candidate.w3x'
    with temp.open('wb') as stream,p.open('rb') as source:
        stream.write(head)
        if wrapped:source.seek(512)
        shutil.copyfileobj(source,stream)
    with op(temp,True) as a:
        for n in data:a.add(n,dst/n)
    checked=0
    with op(temp) as a,op(p) as old:
        for n,b in data.items():assert a.read(n)==b,n
        assert a.read('war3map.j')==newj
        for n in entries:
            if n.startswith('(') or n in data:continue
            try:b=old.read(n)
            except KeyError:continue
            assert a.read(n)==b,n
            checked+=1
        verify_witch_doctor(a.read)
    assert checked>1100 and temp.read_bytes()[:512]==head
    temp.replace(out);report=dict(map=out.name,sha256=hashof(out),previous=p.name,previous_sha256=inputs[k],donor_sha256=donorhash,unchanged_checked=checked,jass_change='map title only',compiled=True)
    out.with_suffix('.verification.json').write_text(json.dumps(report,indent=2));print(k,'built',report['sha256'])
hero_tip='Healing Ward (C) restores nearby allies. Serpent Ward (Z) attacks enemies, and Sentry Ward (X) provides vision and reveals invisible units.|nUltimate: Transmute (V) turns an eligible enemy or neutral unit into gold.|n|nAttacks land and air units.'
if __name__=='__main__':
    cli=argparse.ArgumentParser();cli.add_argument('family',choices=families);cli.add_argument('parent',type=Path);cli.add_argument('donor',type=Path);cli.add_argument('--verify',action='store_true');args=cli.parse_args();main(args.family,args.parent,args.donor,args.verify)

