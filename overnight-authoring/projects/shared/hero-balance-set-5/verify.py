"""Independent packed-map checks for the three pinned Set 5 inputs and outputs."""
import hashlib, json, math, re, struct, sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'tools'))
from map_archive import Archive,parse_object_data

class Map:
    def __init__(self,path,dll):
        self.raw={}; self.values={}
        with Archive(dll,path) as ar:
            self.j=ar.read('war3map.j').decode()
            w=ar.read('war3map.wts').decode('utf-8-sig')
            self.wts={int(n):v for n,v in re.findall(r'(?m)^STRING[ \t]+(\d+)[^\n]*\n(?:[ \t]*//[^\n]*\n)*\{\r?\n([\s\S]*?)\r?\n\}',w)}
            for s in ['w3u','w3a']:
                for prefix in ['war3map','war3mapSkin']:
                    ext=s=='w3a'
                    for group in parse_object_data(ar.read(prefix+'.'+s),ext)[1]:
                        for h,mods in group:
                            id=(h[4:8] if any(h[4:8]) else h[:4]).decode()
                            self.raw[id,prefix]=h,mods
                            for key,kind,data,_ in mods:
                                n=int.from_bytes(data[:4],'little') if ext else 0
                                value=data[8:] if ext else data
                                out=(value[:-1].decode() if kind==3 else struct.unpack('<i' if kind==0 else '<f',value)[0])
                                if isinstance(out,str) and out.startswith('TRIGSTR_'):out=self.wts.get(int(out[8:]),out)
                                self.values[id,key.decode(),n]=out
    def get(self,id,f,lv=0):return self.values.get((id,f,lv))

def run(key,source):
    inputs=json.loads((HERE/'inputs.json').read_text())[key]
    output=ROOT/'build'/'hero-balance-set-5'/key/(inputs['title']+'.w3x')
    report=json.loads(output.with_suffix('.verification.json').read_bytes())
    assert hashlib.sha256(source.read_bytes()).hexdigest()==inputs['sha256']
    assert hashlib.sha256(output.read_bytes()).hexdigest()==report['sha256']
    dll=json.loads((ROOT/'tools.local.json').read_bytes())['stormlib']
    orig=Map(source,dll);cur=Map(output,dll); A=inputs['abilities']
    def seq(id,f,expect):
        for n,target in enumerate(expect,1):
            cell=cur.get(id,f,n)
            if cell is None:cell=A.get(id,{}).get(f,[None]*len(expect))[n-1]
            assert cell==target or (isinstance(cell,(float,int)) and math.isclose(cell,target,abs_tol=.0001)),(key,id,f,n,cell,target)
    def stable(id):
        for pre in ('war3map','war3mapSkin'):assert orig.raw.get((id,pre))==cur.raw.get((id,pre)),(key,id,pre)
    for id in ['ANsg','ANsq','A007','ANfb','A04Z','A00X','A0BI','N00D','E018','E00U','H02J','E00P','A02E','A07G']+A['ANsg']['Hwe1']+A['ANsq']['Hwe1']+A['A007']['Osf1']: stable(id)
    def kit(u,a):assert a in cur.get(u,'uhab').split(','),(u,a)
    for u in inputs['bear_heroes']:kit(u,'Af5b')
    for u,a in [('H02E','As5p'),('E002','Ak5t'),('O00D','Ad5f'),('E011','Ar5b'),('E011','Ar5u')]:kit(u,a)
    for spell,field,stat,limit,base in [('Af5b','Hwe1','uhpm',5,'ANsg'),('As5p','Hwe1','umvs',6,'ANsq'),('Ak5t','Osf1','umvs',3,'A007')]:
        for i,u in enumerate(A[base][field],1):
            v=cur.get(spell,field,i) or u
            if i>limit: assert v==u; continue
            old=inputs['units'][u][stat]
            assert v!=u and cur.get(v,stat)==(round(old*1.1) if stat=='uhpm' else old+20)
            if spell=='Ak5t':assert cur.j.count("GetUnitTypeId(GetTriggerUnit()) == '"+v+"'")==orig.j.count("GetUnitTypeId(GetTriggerUnit()) == '"+u+"'")
    assert [cur.get(u,'udef') for u in A['A0II']['Osf1']]==[3,4,5]
    assert cur.get('u00O','ua1g').split(',')==['air']+inputs['wyrm_targets'].split(',')
    seq('Ad5f','Htb1',[125,175,225,285,350,600])
    seq('AEim','aare',[v+25 if i<3 else v for i,v in enumerate(A['AEim']['aare'])])
    seq('AOcl','Ocl1',A['AOcl']['Ocl1'][:3]+[275,350,580]);seq('AOcl','Ocl2',[6]+A['AOcl']['Ocl2'][1:])
    seq('AOsf','Osf2',[2,3,4,5,7,8])
    for u,hp in zip(A['AOsf']['Osf1'],[600,800,950,1000,1050,1100]):
        assert cur.get(u,'uhpm')==hp
        r=inputs['units'][u]; roll=r['ua1d']*(1+r['ua1s'])/2
        assert abs((cur.get(u,'ua1b')+roll)-1.1*(r['ua1b']+roll))<=.50001
    pit='Ap5c' if inputs['pitlord_shared'] else 'ANca'
    if pit!='ANca':kit('N00P',pit);stable('ANca')
    for id in [pit,'A08O','A05W']:
        seq(id,'aare',[250,260,270,280,290,300]);seq(id,'nca1',[.30,.40,.50,.55,.70,.75])
    for f in ['adur','ahdu']:seq('A0KE',f,[120]*6)
    seq('A0KE','spl1',[.30]*6);seq('A0KE','spl2',[4,5,6,7,8,8])
    for a,n,v in [('ADEC',6,10),('A0KE',6,10),('Ar5b',6,5),('Ar5u',3,15)]:seq(a,'amcs',[v]*n)
    def func(mp,name):return re.search(r'function '+name+r' takes[\s\S]+?endfunction',mp.j)[0]
    brew=lambda f,n,j:int(re.search(rf'udg_summon_{f}\[{n}\]\s*=\s*(\d+)',j)[1])
    old,new=[func(m,'Trig_HERO_Summon_Brewer_Stats_Actions')for m in (orig,cur)]
    for n,hp in enumerate([800,1100,1700,2250,2850,3250],1):
        assert brew('hp',n,new)==hp and str(hp) in cur.get('A0F2','aub1',n)
        avg=brew('att_base',n,old)+2.5
        assert abs(brew('att_base',n,new)+2.5-avg*(1.1 if n>1 else 1))<.50001
    s=func(cur,'Trig_HERO_Absinthe_Actions')
    assert 'GetUnitsInRangeOfLocMatching(BlzGetAbilityRealLevelField(BlzGetUnitAbility(udg_temp_unit, GetSpellAbilityId()), ABILITY_RLF_AREA_OF_EFFECT, udg_abilitylevel - 1)' in s
    for n,v in enumerate(A['A0GC']['aare'],1):assert f'within {v:g} of' in cur.get('A0GC','aub1',n)
    decoy=func(cur,'Trig_SovietSniper_Decoy_Bomb_Loop_Func002Func005Func003C')
    assert '!= 75' not in decoy and ', 75) == 0' in decoy and '> 1' in cur.j
    assert [tick for tick in range(100) if tick%75==0]==[0,75]
    for id in [pit,'A08O','A05W','A0KE','Ar5b','Ar5u','ADEC','Af5b','As5p','Ak5t','Ad5f','AOcl','AOsf','A0GC','A0F2','A0II']:
        assert cur.get(id,'arut') and cur.get(id,'aub1',1)
    print(key,'passed packed spell, unit, trigger, tooltip and isolation checks')
if __name__=='__main__':run(sys.argv[1],Path(sys.argv[2]))

