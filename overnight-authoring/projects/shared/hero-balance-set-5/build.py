"""Build Set 5 from an exact archived predecessor. Run from any directory.
python build.py <799x|solo|ffa> <path-to-input.w3x>
"""
import argparse, copy, hashlib, json, re, shutil, struct, subprocess, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from map_archive import Archive, parse_object_data
from build_map import client_header

P = lambda n: struct.pack('<i', n)
unpack = lambda b: struct.unpack('<i', b)[0]
sha = lambda b: hashlib.sha256(b).hexdigest()
ZERO = bytes(4)
RANK = range(1, 7)
HP = [800, 1100, 1700, 2250, 2850, 3250]
PCT = [30, 40, 50, 55, 70, 75]
RAD = [250, 260, 270, 280, 290, 300]
LINK = [4, 5, 6, 7, 8, 8]
BOLT = [125, 175, 225, 285, 350, 600]
WOLFHP = [600, 800, 950, 1000, 1050, 1100]
WOLFCOUNT = [2, 3, 4, 5, 7, 8]

class Objects:
    def __init__(self, b, ext):
        self.ext = ext
        self.version, self.groups = parse_object_data(b, ext)
        self.idx = {(h[4:8] if h[4:8] != ZERO else h[:4]).decode(): (h, mods)
                    for group in self.groups for h, mods in group}
        assert self.encode() == b
    def encode(self):
        out = bytearray(self.version)
        for g in self.groups:
            out += P(len(g))
            for h, mods in g:
                out += h + P(len(mods))
                for k,t,v,s in mods: out += k + P(t) + v + s
        return bytes(out)
    def clone(self, src, dst):
        assert dst not in self.idx
        if src not in self.idx: return
        h, mods = self.idx[src]
        new = (h[:4] + dst.encode() + h[8:], copy.deepcopy(mods))
        self.groups[1].append(new)
        self.idx[dst] = new
    def find(self, id, f, lv):
        if id not in self.idx: return None
        hits=[m for m in self.idx[id][1] if m[0]==f.encode() and (not self.ext or unpack(m[2][:4])==lv)]
        assert len(hits)<=1,(id,f,lv)
        return hits[0] if hits else None
    def set(self,id,f,lv,ty,val,ptr=0):
        m=self.find(id,f,lv)
        pre=(P(lv)+P(ptr)) if self.ext else b''
        if m:
            assert m[1]==ty or {m[1],ty} <= {1,2}, (id,f,m[1],ty)
            ty=m[1]; pre=m[2][:8] if self.ext else b''
        data=pre+(val.encode()+b'\0' if ty==3 else P(val) if ty==0 else struct.pack('<f',val))
        if m: m[2]=data
        else: self.idx[id][1].append([f.encode(),ty,data,ZERO])
    def string(self,id,f,lv=0):
        m=self.find(id,f,lv)
        assert m and m[1]==3,(id,f,lv)
        return m[2][8 if self.ext else 0:-1].decode()

def change_function(j, name, callback):
    pattern=r'(?m)^function '+re.escape(name)+r' takes\b[\s\S]*?^endfunction\b'
    result,n=re.subn(pattern,lambda m:callback(m[0]),j)
    assert n==1,name
    return result

def replace1(s,pat,r):
    s,n=re.subn(pat,r,s)
    assert n==1,(pat,n)
    return s

def build(key,source):
    meta=json.loads((HERE/'inputs.json').read_text())[key]
    assert sha(source.read_bytes()) == meta['sha256'], 'Requires the exact predecessor SHA-256'
    cfg=json.loads((ROOT/'tools.local.json').read_text())
    dst=ROOT/'build'/'hero-balance-set-5'/key
    dst.mkdir(parents=True,exist_ok=True)
    out=dst/(meta['title']+'.w3x')
    archive=lambda path,write=False: Archive(cfg['stormlib'],path,write)
    with archive(source) as a:
        data={}
        for n in ['war3map.w3i','war3map.wts','war3map.j','war3map.w3a','war3mapSkin.w3a','war3map.w3u','war3mapSkin.w3u']:
            data[n]=a.read(n)
        oldnames=set(a.names())
    obj={n:Objects(b,n.endswith('a')) for n,b in data.items() if n.endswith(('w3a','w3u'))}
    abilities,askin,units,uskin=(obj[n] for n in ['war3map.w3a','war3mapSkin.w3a','war3map.w3u','war3mapSkin.w3u'])
    before_j=j=data['war3map.j'].decode('utf8')
    wts=data['war3map.wts'].decode('utf8')
    strings={int(a):b for a,b in re.findall(r'(?m)^STRING[ \t]+(\d+)[^\n]*\n(?:[ \t]*//[^\n]*\n)*\{\r?\n([\s\S]*?)\r?\n\}',wts.lstrip('\ufeff'))}
    seq=max(strings)+1
    added={}
    def txt(s):
        nonlocal seq
        if s not in added:
            added[s]=seq;seq+=1
        return 'TRIGSTR_'+str(added[s])
    def resolve(s):
        if not s.startswith('TRIGSTR_'):return s
        k=int(s[8:])
        return strings[k] if k in strings else next(t for t,n in added.items() if n==k)
    def clone(src,dst,unit=False):
        assert all(dst not in ob.idx for ob in obj.values()) and ("'"+dst+"'") not in before_j
        main,skin=(units,uskin) if unit else (abilities,askin)
        assert src in main.idx or src in skin.idx,src
        main.clone(src,dst);skin.clone(src,dst)
        if not unit and dst in askin.idx:
            for f,ty,v,_ in list(askin.idx[dst][1]):
                if ty!=3:continue
                lv=unpack(v[:4]);field=f.decode()
                orig=resolve(askin.string(dst,field,lv))
                if '<'+src+',' in orig:
                    askin.set(dst,field,lv,3,txt(orig.replace('<'+src+',','<'+dst+',')))
    def swap(hero,old,new):
        arr=(units.string(hero,'uhab') if units.find(hero,'uhab',0) else meta['pit_kit'] if hero=='N00P' else '').split(',')
        assert arr.count(old)==1,(hero,arr,old)
        arr[arr.index(old)]=new;units.set(hero,'uhab',0,3,','.join(arr))
    def tips(id,rows,desc):
        for i,s in enumerate(rows,1):askin.set(id,'aub1',i,3,txt(s))
        askin.set(id,'arut',0,3,txt(desc+'|n|n'+'|n'.join(f'|cffffcc00Level {i}|r - {s}' for i,s in enumerate(rows,1))))
    A=meta['abilities'];U=meta['units']
    # Native geometry and armor. Preserve every other target flag.
    for i,u in enumerate(A['A0II']['Osf1']): units.set(u,'udef',0,0,i+3)
    assert 'air' not in meta['wyrm_targets']
    units.set('u00O','ua1g',0,3,'air,'+meta['wyrm_targets'])
    tips('A0II',[f"Summons a magic-immune Frost Wyrm with {i+2} armor. Its primary splash attack can hit ground and air. Frost Breath disables buildings." for i in [1,2,3]],'Summon Frost Wyrm')
    # Clone the spell and the changing units. Unchanged ranks keep their original units.
    setups=[('ANsg','Af5b','Hwe1',meta['bear_heroes'],'uhpm',5,'b'),('ANsq','As5p','Hwe1',['H02E'],'umvs',6,'p'),('A007','Ak5t','Osf1',['E002'],'umvs',3,'t')]
    for old,new,field,heroes,stat,limit,letter in setups:
        clone(old,new); cloned={}; lines=[]
        for hero in heroes:swap(hero,old,new)
        for i,u in enumerate(A[old][field],1):
            val=U[u][stat]
            if i<=limit:
                val=(val*11+5)//10 if letter=='b' else val+20
                if u not in cloned:
                    c=f'n5{letter}{i}';clone(u,c,True);cloned[u]=c;units.set(c,stat,0,0,val)
                    if letter=='t':
                        # Keep both versions in all existing treant-specific classification triggers.
                        expr="GetUnitTypeId(GetTriggerUnit()) == '"+u+"'"
                        assert before_j.count("'"+u+"'")==before_j.count(expr) and j.count(expr)>0,(key,u)
                        j=j.replace(expr,"("+expr+" or GetUnitTypeId(GetTriggerUnit()) == '"+c+"')")
                abilities.set(new,field,i,3,cloned[u])
            count=A[old]['Osf2' if field=='Osf1' else 'Hwe2'][i-1]
            duration=A[old]['adur'][i-1]
            noun={'b':'bear','p':'quilbeast','t':'treant'}[letter]
            lines.append(f"Summons {count} {noun}{'s' if count!=1 else ''} for {duration:g} seconds. Each has {val} "+('HP.' if letter=='b' else 'movement speed.') + (' Abilities: '+U[u]['skills']+'.' if U[u]['skills'] else ''))
        tips(new,lines,{'b':'Falcon bears','p':'Summon Quilbeast','t':'Force of Nature'}[letter])
    # Preserve shop and Shadow versions.
    clone('ANfb','Ad5f');swap('O00D','ANfb','Ad5f')
    for i,v in enumerate(BOLT,1):abilities.set('Ad5f','Htb1',i,2,float(v),1)
    tips('Ad5f',[f"Deals {v} damage and stuns a non-mechanical enemy for {A['ANfb']['adur'][i]:g} seconds ({A['ANfb']['ahdu'][i]:g} against heroes)." for i,v in enumerate(BOLT)],'Firebolt')
    for i,v in enumerate(A['AEim']['aare'][:3],1):abilities.set('AEim','aare',i,2,v+25)
    # Native Immolation text references AreaN where supplied. Surface effective radii explicitly.
    def augment(id,old,fn):
        for field,lv in [('aub1',i) for i in range(1,int(len(fn))+1)]+[('arut',0)]:
            val=resolve(askin.string(id,field,lv))
            extra=fn[lv-1] if lv else ' / '.join(str(v) for v in fn)
            askin.set(id,field,lv,3,txt(val+'|n'+old+' '+str(extra)+'.'))
    augment('AEim','Radius by rank:',[int(x+(25 if i<3 else 0)) for i,x in enumerate(A['AEim']['aare'])])
    # Use Solo Pit Lord's agreed percentage progression on the three heroes.
    pit='ANca'
    if meta['pitlord_shared']:
        pit='Ap5c';clone('ANca',pit);swap('N00P','ANca',pit)
    for id in [pit,'A08O','A05W']:
        for i,v,r in zip(RANK,PCT,RAD):
            abilities.set(id,'nca1',i,2,v/100,1);abilities.set(id,'aare',i,2,r)
        tips(id,[f'Basic attacks deal {v}% secondary damage to eligible enemies within {r} of the target.' for v,r in zip(PCT,RAD)],'Cleaving Attack')
    # Shared Far Seer / Zeus / Elder Sage lightning. Wolves are also learned by Thrall.
    dmg=A['AOcl']['Ocl1'][:3]+[275,350,580];targets=[6]+A['AOcl']['Ocl2'][1:]
    for i in RANK:
        if i>=4: abilities.set('AOcl','Ocl1',i,2,dmg[i-1],1)
        if i==1: abilities.set('AOcl','Ocl2',i,0,6,2)
    tips('AOcl',[f'Deals {int(v)} damage on the first hit. Hits up to {t} targets in total, losing {round(loss*100)}% damage per bounce.' for v,t,loss in zip(dmg,targets,A['AOcl']['Ocl3'])],'Chain Lightning')
    wolfrows=[]
    for i,u in enumerate(A['AOsf']['Osf1'],1):
        row=U[u];dice,sides=row['ua1d'],row['ua1s'];bonus=int((row['ua1b']+dice*(1+sides)/2)*.1+.5);base=row['ua1b']+bonus
        units.set(u,'uhpm',0,0,WOLFHP[i-1]);units.set(u,'ua1b',0,0,base)
        abilities.set('AOsf','Osf2',i,0,WOLFCOUNT[i-1],2)
        wolfrows.append(f"Summons {WOLFCOUNT[i-1]} wolves for {A['AOsf']['adur'][i-1]:g} seconds. Each has {WOLFHP[i-1]} HP and {base+dice}-{base+dice*sides} attack damage. Abilities: {row['skills']}.")
    tips('AOsf',wolfrows,'Feral Spirit')
    # Triggered brewer stats are applied after spawning; preserve the armor and skill loadouts.
    brewerrows=[]
    def brew(s):
        for i,hp in enumerate(HP,1):
            pat=lambda f:rf'(set udg_summon_{f}\[{i}\]\s*=\s*)(\d+)'
            b=int(re.search(pat('att_base'),s)[2]);b=b+(int((b+2.5)*.1+.5) if i>1 else 0)
            s=replace1(s,pat('att_base'),lambda m:m[1]+str(b));s=replace1(s,pat('hp'),lambda m:m[1]+str(hp))
            armor=int(re.search(pat('armor'),s)[2])
            cleave=['A0BU','ACce','A0FW','A08R','A08Q','A02E'][i-1]
            skills=f'Cleave <{cleave},DataA1,%>%'
            if i>=3:skills+=', Permanent Immolation, Plate Armor'
            if i>=4:skills+=', Taunt'
            if i==6:skills+=', Spell Immunity'
            brewerrows.append(f'Summons two brewers for 50 seconds. Each has {hp} HP, {armor} armor and {b+1}-{b+4} attack damage.'+ ' |n'+skills+'.')
        return s
    j=change_function(j,'Trig_HERO_Summon_Brewer_Stats_Actions',brew)
    tips('A0F2',brewerrows,'Summon Brewers')
    def absinthe(s):
        for i in (1,2,3):
            s=replace1(s,rf'(?m)^[ \t]*set udg_temp_AoE_array\[{i}\]\s*=\s*\d+\.\d+\r?\n','')
        return replace1(s,r'GetUnitsInRangeOfLocMatching\(udg_temp_AoE_array\[udg_abilitylevel\]',
                        'GetUnitsInRangeOfLocMatching(BlzGetAbilityRealLevelField(BlzGetUnitAbility(udg_temp_unit, GetSpellAbilityId()), ABILITY_RLF_AREA_OF_EFFECT, udg_abilitylevel - 1)')
    j=change_function(j,'Trig_HERO_Absinthe_Actions',absinthe)
    tips('A0GC',[f'Gives eligible friendly units within {v:g} of the target point an Anti-magic Shell that absorbs <A0FI,DataC{i}> spell damage for <A0FI,Dur{i}> seconds.' for i,v in enumerate(A['A0GC']['aare'],1)],'Absinthe')
    # Ratling-only cost changes. Duration covers both normal units and heroes.
    clone('A00X','Ar5b');swap('E011','A00X','Ar5b')
    clone('A0BI','Ar5u');swap('E011','A0BI','Ar5u')
    for id,cost,n in [('A0KE',10,6),('ADEC',10,6),('Ar5b',5,6),('Ar5u',15,3)]:
        for i in range(1,n+1):abilities.set(id,'amcs',i,0,cost)
    for i,n in enumerate(LINK,1):
        for f,v,p,t in [('adur',120,0,2),('ahdu',120,0,2),('spl1',.30,1,2),('spl2',n,2,0)]:abilities.set('A0KE',f,i,t,v,p)
    tips('A0KE',[f'Links up to {n} allies per cast for 120 seconds. A linked unit shares 30% of incoming damage across linked allies. Costs 10 mana.' for n in LINK],'Spirit Link')
    # The timer checks multiples of 75. Remove the contradictory tick-75 exclusion.
    def decoy(s):
        return replace1(s,r'[ \t]*if \( not \( udg_SovietSniper_DB_Duration\[udg_SovietSniper_CV\] != 75 \) \) then\s+return false\s+endif\r?\n','')
    j=change_function(j,'Trig_SovietSniper_Decoy_Bomb_Loop_Func002Func005Func003C',decoy)
    decoy_damage=[int(float(re.search(rf'set udg_SovietSniper_DB_Damage_Per_Lvl\[{i}\]\s*=\s*(\d+(?:\.\d+)?)',j)[1])) for i in RANK]
    tips('ADEC',[f"Throws a decoy that explodes two seconds after landing, dealing {decoy_damage[i-1]} scripted damage and stunning nearby enemies. "+('No taunt at this rank.' if i==1 else 'Taunts on landing and again 1.5 seconds later.')+" Costs 10 mana." for i in RANK],'Decoy Bomb')
    augment('Ar5b','Mana cost:',[5]*6);augment('Ar5u','Mana cost:',[15]*3)
    # Keep both map-selection and lobby names current.
    w3i=data['war3map.w3i'];end=w3i.index(0,28);old=w3i[28:end].decode()
    data['war3map.w3i']=w3i[:28]+txt(meta['title']).encode()+w3i[end:]
    wts=wts.rstrip('\r\n')+'\r\n'+''.join(f'\r\nSTRING {n}\r\n{{\r\n{v}\r\n}}\r\n' for v,n in added.items())
    data['war3map.wts']=wts.encode();data['war3map.j']=j.encode()
    data.update({n:ob.encode() for n,ob in obj.items()})
    for n,b in data.items():(dst/n).write_bytes(b)
    compile_result=subprocess.run([cfg['pjass'],cfg['common_j'],cfg['blizzard_j'],str(dst/'war3map.j')],capture_output=True)
    (dst/'compile.log').write_bytes(compile_result.stdout+compile_result.stderr)
    assert compile_result.returncode==0, str(dst/'compile.log')
    head,hadhead=client_header(key,data['war3map.w3i'],data['war3map.wts'],source)
    staged=dst/'verified-candidate.w3x'
    with source.open('rb') as src,staged.open('wb') as target:
        target.write(head)
        if hadhead:src.seek(512)
        shutil.copyfileobj(src,target)
    with archive(staged,True) as pack:
        for n in data:pack.add(n,dst/n)
    # Some MPQs omit their listfile. Supplement it with repository file names for that family.
    candidates=oldnames|{str(p.relative_to(ROOT/'projects'/key/'src')) for p in (ROOT/'projects'/key/'src').rglob('*') if p.is_file()}
    unchanged=0
    with archive(staged) as pack,archive(source) as baseline:
        for n,b in data.items():
            assert pack.read(n)==b,n
        for n in candidates:
            if n in data or n.startswith('('):continue
            try:oldbytes=baseline.read(n)
            except KeyError:continue
            assert pack.read(n)==oldbytes,n
            unchanged+=1
    assert unchanged>1100 and staged.read_bytes()[:512]==head
    staged.replace(out)
    report={'map':out.name,'sha256':sha(out.read_bytes()),'previous':source.name,'previous_sha256':meta['sha256'],'unchanged_entries_checked':unchanged,'compiled':True,'roundtrip':True,'brewers':brewerrows,'wolves':wolfrows}
    out.with_suffix('.verification.json').write_text(json.dumps(report,indent=2))
    print(out,report['sha256'],unchanged)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('key',choices=['799x','solo','ffa']);p.add_argument('source',type=Path)
    args=p.parse_args();build(args.key,args.source)

