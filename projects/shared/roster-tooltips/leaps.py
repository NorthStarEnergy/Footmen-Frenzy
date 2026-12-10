"""Repair the installed leaps and Craggy Exterior, including editable triggers."""
import json, re, shutil, struct, sys
from pathlib import Path
from stage import ROOT, SHA, FAMILIES, Archive, Map, patch, func, text, build_map
sys.path.insert(0,str(ROOT/'projects/shared/akama-silence'))
from cleanup import wct_rows, wct_encode

POWER={'A0W4':75,'A0W3':100,'A0W5':175}
CE='Trig_Avalanche_Craggy_Exterior_Stun_Func001Func007Func027C'
RENAMES={'HCr_Caster_Group':'Pounce_Group','HCr_Caster_Count':'Pounce_Count'}

def replace(s,a,b,count=1):
    assert s.count(a)==count,(a,s.count(a),count)
    return s.replace(a,b)

def script(s):
    # WCT may split globals and executable code across two records.
    nl='\r\n' if '\r\n' in s else '\n'
    anchor='real array udg_HCr_Setup_Damage'
    if anchor in s:
        s=replace(s,anchor,nl.join(['group udg_Pounce_Group= null','integer udg_Pounce_Count= 0',
                                    'real array udg_Pounce_Damage',anchor]))
    anchor='set udg_HCr_Caster_Group=CreateGroup()'
    if anchor in s:
        s=replace(s,anchor,anchor+nl+'    set udg_Pounce_Group=CreateGroup()')
    if 'function Trig_Pounce_Cast_Actions takes' in s:
        i=s.index('function Trig_Pounce_Cast_Func001C takes')
        e=s.index('endfunction',s.index('function InitTrig_Pounce_Loop takes',i))
        p=s[i:e]
        for old,new in RENAMES.items(): p=p.replace('udg_'+old,'udg_'+new)
        p=replace(p,'udg_HCr_Setup_Damage[1]','udg_Pounce_Damage[udg_HCr_CV]',3)
        p=replace(p,'udg_HCr_Setup_Damage[udg_HCr_Level[udg_HCr_CV]]','udg_Pounce_Damage[udg_HCr_CV]')
        s=s[:i]+p+s[e:]
        # Keep the inclusive <= predicate, and move damage and stun onto its true branch.
        s,n=re.subn('(if \\( '+CE+r'\(\) \) then\r?\n)[ \t]*else\r?\n',r'\1',s)
        assert n==1
    return s

def check(s):
    assert ' <= 400.00 ' in func(s,CE)
    hit=func(s,'Trig_Avalanche_Craggy_Exterior_Stun_Actions').split(CE+'() ) then')[1].split('endif')[0]
    assert 'else' not in hit and 'UnitDamageTargetBJ' in hit and '"thunderbolt"' in hit
    assert re.findall(r'set udg_HCr_Setup_Damage\[1\]=([\d.]+)',s)==['225.00']
    p=s[s.index('function Trig_Pounce_Cast_Func001C takes'):s.index('function InitTrig_Pounce_Loop takes')]
    assert not any(name in p for name in (*RENAMES,'HCr_Setup_Damage'))
    for i,(id,v) in enumerate(POWER.items(),8):
        f='Trig_Pounce_Cast_Func%03dC'%i
        assert id in func(p,f)
        assert re.search(re.escape(f+'() ) then')+r'\s+set udg_Pounce_Damage\[udg_HCr_CV\]='+str(v)+r'\.00',p)
    assert 'udg_Pounce_Damage[udg_HCr_CV], ATTACK_TYPE_NORMAL' in p
    assert 'GetUnitsInRangeOfLocAll(225.00' in p
    for group,loop in [('Pounce_Group','Pounce'),('HCr_Caster_Group','Holy_Crash')]:
        assert f'ForGroupBJ(udg_{group}, function Trig_{loop}_Loop_' in s
        assert s.count(f'set udg_{group}=CreateGroup()')==1

def solo_gui(g):
    # Preserve GUI actions, trigger IDs and WCT slots. Clone three typed
    # variable definitions with fresh IDs and their corresponding tree nodes.
    P=lambda v:struct.pack('<I',v)
    U=lambda pos:struct.unpack_from('<I',g,pos)[0]
    assert g[:12]==b'WTG!'+P(0x80000004)+P(7)
    i=12
    for _ in range(7):
        table=i
        total,dead=U(i),U(i+4)
        i+=8+4*dead
    assert all(U(pos)<total for pos in range(table+8,i,4))
    i+=12
    count_pos=i
    count=U(i)
    i+=4
    newvars=nodes=b''
    mapping={**RENAMES,'HCr_Setup_Damage':'Pounce_Damage'}
    added=0
    for _ in range(count):
        start=i
        name=g[start:g.index(0,i)].decode()
        i=g.index(0,g.index(0,i)+1)+1+16
        i=g.index(0,i)+1+8
        assert U(i-8)&0xffffff < total
        if name in mapping:
            key=mapping[name].encode()
            ident=P(0x6000000+total+added)
            parent=g[i-4:i]
            newvars+=key+g[start+len(name):i-8]+ident+parent
            nodes+=P(64)+ident+key+b'\0'+parent
            added+=1
    assert added==3
    body=g[i+4:]
    lo=body.index(b'Pounce Cast\0')
    hi=body.index(b'Staff of the River\0',lo)
    p=body[lo:hi]
    for old,new in RENAMES.items():
        p=p.replace(old.encode()+b'\0',new.encode()+b'\0')
    arr=lambda name:name+b'\0'+P(0)+P(1)
    cv=P(1)+b'HCr_CV\0'
    target=arr(b'Pounce_Damage')+cv
    p=replace(p,arr(b'HCr_Setup_Damage')+P(3)+b'1\0',target,3)
    p=replace(p,arr(b'HCr_Setup_Damage')+P(1)+arr(b'HCr_Level')+cv,target)
    assert b'HCr_Setup_Damage' not in p
    body=body[:lo]+p+body[hi:]
    # GUI stores the effects in ELSE. Skip only distances strictly above 400.
    lo=body.index(b'Avalanche Craggy Exterior Stun\0')
    hi=body.index(b'Avalanche Seismic Fury Learn\0',lo)
    tail=b'\0'+P(0)+P(0)+P(3)+b'400.00\0'
    body=body[:lo]+replace(body[lo:hi],b'OperatorLessEq'+tail,b'OperatorGreater'+tail)+body[hi:]
    return (g[:table]+P(total+added)+g[table+4:count_pos]+P(count+added)+g[count_pos+4:i]
            +newvars+P(U(i)+added)+body+nodes)

def tips_for(d):
    tips={}
    for id in ['AHCR','ACRA']:
        learn,ranks=text.render(d,id)
        tips[id,'arut',0]=learn
        tips.update({(id,'aub1',n):s for n,s in enumerate(ranks,1)})
    wolf=[]
    for n,(id,v) in enumerate(POWER.items(),1):
        assert d.val(id,'alev')==1
        costs='  •  '.join('%s %g'%(label,d.val(id,f,1)) for label,f in
                            [('Mana','amcs'),('Cooldown (s)','acdn'),('Cast range','aran')])
        msg=f'Leap to the target area. On landing, deal {v} damage to enemies within 225 range and knock them into the air for 1 second.|n'+costs
        tips[id,'arut',0]=tips[id,'aub1',1]=msg
        row=replace(d.val('A0W2','aub1',n),'Pounce,',f'Pounce ({v} damage, 225 radius),')
        tips['A0W2','aub1',n]=row
        wolf.append(f'Rank {n}  '+row)
    tips['A0W2','arut',0]='|n'.join(wolf)
    assert max(len(x.encode()) for x in tips.values())<1024
    return tips

def stage(dst,k,f,dll,base):
    title=f+' Hero Trigger Fixes'
    with Archive(dll,base) as a:
        d=Map(a)
        j=script(d.j)
        check(j)
        j,n=re.subn(r'call SetMapName\("[^"\r\n]*"\)',f'call SetMapName("{title}")',j)
        assert n==1
        tips=tips_for(d)
        data=patch(d,tips)
        # Remove the retired explanatory wording from unused string copies too.
        data['war3map.wts']=data['war3map.wts'].replace(b' Pounce can change rank 1 damage to 75, 100 or 175.',b'').replace(
            b'ranged attackers farther than 400 away',b'ranged attackers within 400 range')
        i=a.read('war3map.w3i')
        data.update({'war3map.j':j.encode(),'war3map.w3i':i[:28]+title.encode()+i[i.index(0,28):]})
        if k=='solo':
            data['war3map.wtg']=solo_gui(a.read('war3map.wtg'))
        else:
            ffa=k=='ffa'
            w=a.read('war3map.wct')
            head,rows=wct_rows(w,ffa)
            assert wct_encode(head,rows,ffa)==w
            rows=[script(b.decode()).encode() for b in rows]
            check(b'\n'.join(rows).decode())
            data['war3map.wct']=wct_encode(head,rows,ffa)
            assert wct_rows(data['war3map.wct'],ffa)==(head,rows)
    path=dst/'projects'/k
    (path/'src').mkdir(parents=True,exist_ok=True)
    (path/'release').mkdir(exist_ok=True)
    rel=path/'release'/base.name
    shutil.copy2(base,rel)
    (path/'project.json').write_text(json.dumps(dict(map_type=f,sha256=SHA(rel.read_bytes()),release=rel.name)))
    for name,b in data.items():(path/'src'/name).write_bytes(b)
    if '--stage' in sys.argv:return
    build_map.build(k,title+'.w3x',False)
    packed=dst/'build'/k/(title+'.w3x')
    with Archive(dll,packed) as a:
        e=Map(a)
        assert e.j==j and e.stock==d.stock and e.parent==d.parent
        check(e.j)
        for id,fields in d.obj.items():
            assert e.obj[id]=={(field,n):tips.get((id,field,n),v) for (field,n),v in fields.items()},id
        assert all(e.val(*key)==val for key,val in tips.items())
        # Refresh the complete current guide from this archive.
        from stage import plan
        heroes,spells,_,overrides=plan(e,k)
        ranks={id:[overrides.get(id,{}).get(n,e.val(id,'aub1',n))
                   for n in range(1,e.val(id,'alev')+1)] for id in spells}
        report=dict(map=packed.name,sha256=SHA(packed.read_bytes()),heroes={u:e.kit(u) for u in heroes},
                    picks={u:e.val(u,'utub') for u in heroes},titles={id:e.name(id) for id in spells},
                    ranks=ranks,pounce=[e.val(id,'aub1',1) for id in POWER])
        (path/'checked.json').write_text(json.dumps(report,ensure_ascii=False),'utf8')

if __name__=='__main__':
    dst=ROOT/'build'/'hero-trigger-fixes'
    dst.mkdir(exist_ok=True)
    shutil.copyfile(ROOT/'tools.local.json',dst/'tools.local.json')
    build_map.ROOT=dst
    dll=json.loads((dst/'tools.local.json').read_bytes())['stormlib']
    for k,f in FAMILIES.items():
        base,=(Path.home()/'Documents/Warcraft III/Maps/Tests'/f).glob('*.w3x')
        print(k,base.name,flush=True)
        stage(dst,k,f,dll,base)
