"""Stage and check Akama's tooltip/trigger cleanup from the installed test maps.
Run at the repo root, then use tools/Install-Wc3Map.ps1 on the checked outputs.
All unrelated archive entries and the original game balance tables are retained.
"""
from pathlib import Path
import hashlib
import json
import re
import shutil
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'tools'), str(ROOT/'projects/shared/hero-balance-set-5')]
from build import Objects
import build_map
from map_archive import Archive

U = lambda b, p: struct.unpack_from('<I', b, p)[0]
P = lambda n: struct.pack('<I', n)
SHA = lambda b: hashlib.sha256(b).hexdigest()
FAMILIES = {'799x':'799X', 'solo':'Solo Foots', 'ffa':'FFA Foots'}
RETIRED = r'Akama_(?:SC_\w+|Point|Real|Integer)'
CLONE_FN = r'(?m)^function (?:InitTrig|Trig)_Akama_Shadow_Clone_\w+ takes [\s\S]*?^endfunction[ \t]*\r?\n'
GLOBALS = ('hashtable AKV_Data=null\ntrigger array AkamaDrainWatch\n'
           'unit array AkamaDrainHero\nreal array AkamaDrainPulse\nboolean array AkamaDrainTick\n')
WTS = re.compile(rb'(?m)^STRING (\d+)[^{]*\{\r?\n([\s\S]*?)\r?\n\}')

def once(s, old, new):
    assert s.count(old)==1, old[:80]
    return s.replace(old, new)

def purge(s):
    # These initialization loops are exclusively for the old clone arrays.
    s = re.sub(r'(?m)^    set i=0\s+loop\s+exitwhen \( i > [01] \)\s+set udg_'+RETIRED+
               r'\[i\]=0\s+set i=i \+ 1\s+endloop\r?\n','',s)
    s = re.sub(CLONE_FN, '', s)
    s = re.sub(r'(?m)^[ \t]*(?:call InitTrig_Akama_Shadow_Clone_\w+\(\)|trigger gg_trg_Akama_Shadow_Clone_.*|'
               r'(?:group|location|unit|integer|real|set)(?: array)? udg_'+RETIRED+r'\b.*)\r?\n','',s)
    assert not re.search(r'Akama_Shadow_Clone|udg_'+RETIRED+r'\b',s)
    return s

def fn(s,name):
    return re.search(r'(?ms)^function '+name+r' takes .*?^endfunction',s)[0]

def runtime(s,title):
    # Keep the native drain, exact damage-event guards and post-mitigation cap.
    old=fn(s,'AkamaDrainCast')
    start=old.index("            if GetUnitTypeId(caster) == 'hSHC' then")
    end=old.index("            if GetUnitTypeId(hero) == 'E00Z' then")
    new=old[:start]+old[end:]
    new=re.sub(r'(?m)^    (?:local unit hero = caster|set hero = null)\r?\n','',new)
    new=re.sub(r'\bhero\b','caster',new)
    s=once(s,old,new)
    s=once(s,'Pay only the extra healing here. The clone loop still forwards its native life once.',
           'Native Life Drain handles the base healing. Add the bonus once.')
    s=purge(s)
    s,n=re.subn(r'call SetMapName\("[^"\r\n]*"\)',f'call SetMapName("{title}")',s)
    assert n==1 and s.count('call InitAkamaDrain()')==s.count('call AKV_Init()')==1
    assert s.count("hp + 0.20 * RMinBJ(amount, GetWidgetLife(target))")==1
    return s

def wct_rows(w, ffa):
    i=w.index(0,4 if ffa else 8)+1
    head=w[:i]
    rows=[]
    while i<len(w):
        n=U(w,i)
        rows.append(w[i+4:i+4+n])
        i+=4+n
        if ffa and len(rows)==1:
            assert U(w,i)==1
            i+=4
    assert i==len(w)
    return head,rows

def wct_encode(head,rows,ffa):
    return head+b''.join((P(1) if ffa and i==1 else b'')+P(len(b))+b for i,b in enumerate(rows))

def solo_editor(g, rows, helpers):
    # Modern WTG counts include deleted IDs. Preserve IDs/order for other GUI
    # records and keep the WCT text slots aligned with the surviving triggers.
    assert g[:12]==b'WTG!'+P(0x80000004)+P(7)
    i=12
    tables=[]
    for _ in range(7):
        count,n=U(g,i),U(g,i+4)
        tables.append((count,[U(g,i+8+4*k) for k in range(n)]))
        i+=8+4*n
    prefix=g[i:i+12]
    i+=12
    num=U(g,i)
    i+=4
    variables=[]
    retired=[]
    for _ in range(num):
        start=i
        name=g[i:g.index(0,i)]
        i=g.index(0,g.index(0,i)+1)+1+16
        i=g.index(0,i)+1+8
        if re.fullmatch(RETIRED.encode(),name):
            ident,parent=U(g,i-8),U(g,i-4)
            retired.append(P(64)+P(ident)+name+b'\0'+P(parent))
            tables[6][1].append(ident & 0xffffff)
        else:
            variables.append(g[start:i])
    count=U(g,i)
    body=g[i+4:]
    for entry in retired:
        body=once(body,entry,b'')
    rx=rb'([\x08\x20])\0\0\0([^\0]+)\0[^\0]*\0[\x00\x01]\0\0\0(...)[\x03\x05]'
    triggers=list(re.finditer(rx,body,re.S))
    assert len(triggers)==len(rows)-1
    ix=next(k for k,m in enumerate(triggers) if m[2]==b'Akama Shadow Clone Cast')
    assert all(m[2].startswith(b'Akama Shadow Clone ') for m in triggers[ix:ix+6])
    assert triggers[ix+6][2]==b'Akama Learn Blink'
    assert not any(rows[ix+1:ix+7])
    first=triggers[ix]
    for m in triggers[ix+1:ix+6]:
        tables[3][1].append(int.from_bytes(m[3],'little'))
    header=first[0].replace(first[2],b'Akama Field Spells')
    flags=list(struct.unpack_from('<6I',body,first.end()))
    flags[1],flags[5]=1,0  # custom text, no GUI actions
    body=body[:first.start()]+header+struct.pack('<6I',*flags)+body[triggers[ix+6].start():]
    init='function InitTrig_Akama_Field_Spells takes nothing returns nothing\n    call InitAkamaDrain()\n    call AKV_Init()\nendfunction\n'
    rows[ix+1:ix+7]=[('globals\n'+GLOBALS+'endglobals\n'+helpers+init+'\0').encode()]
    rows[-1]=purge(once(rows[-1].decode(),'call InitTrig_Akama_Shadow_Clone_Cast()',
                         'call InitTrig_Akama_Field_Spells()')).encode()
    assert len(list(re.finditer(rx,body,re.S)))==len(rows)-1
    assert len(retired)==8
    ids=b''.join(P(total)+P(len(dead))+b''.join(map(P,dead)) for total,dead in tables)
    return g[:12]+ids+prefix+P(len(variables))+b''.join(variables)+P(count-len(retired)-5)+body

def editor(k,w,g,s):
    names=re.findall(r'(?m)^function ((?:AKV_|AkamaDrain)\w+|InitAkamaDrain) takes',s)
    helpers='\n'.join(fn(s,name) for name in names)+'\n'
    ffa=k=='ffa'
    head,rows=wct_rows(w,ffa)
    assert wct_encode(head,rows,ffa)==w
    if k=='solo':
        g=solo_editor(g,rows,helpers)
    else:
        assert len(rows)==2
        for i,b in enumerate(rows):
            t=b.decode()
            if 'trigger gg_trg_Akama_Shadow_Clone_Cast=' in t:
                t=once(t,'trigger gg_trg_Akama_Shadow_Clone_Cast=',GLOBALS+'trigger gg_trg_Akama_Shadow_Clone_Cast=')
            if 'function InitTrig_Akama_Shadow_Clone_Cast takes' in t:
                t=once(t,'function InitTrig_Akama_Shadow_Clone_Cast takes',helpers+'function InitTrig_Akama_Shadow_Clone_Cast takes')
                t=once(t,'call InitTrig_Akama_Shadow_Clone_Cast()', 'call InitAkamaDrain()\n    call AKV_Init()')
            rows[i]=purge(t).encode()
    w=wct_encode(head,rows,ffa)
    assert wct_rows(w,ffa)==(head,rows)
    assert not re.search(rb'Akama[ _]Shadow[ _]Clone|Akama_SC_',w+g)
    assert w.count(b'call InitAkamaDrain()')==w.count(b'call AKV_Init()')==1
    assert helpers.encode() in w
    return w,g

def tooltips(a):
    # These missing overrides inherit the verified stock AEsh and ANdr values.
    fallback={('A0LH','acdn',3):8,('A0LH','acdn',4):8,('ALDR','acdn',3):8,
              ('ALDR','acdn',4):8,('ALDR','amcs',1):75}
    v=Objects(a.read('war3map.w3a'),True)
    assert v.idx['A0LH'][0][:4]==b'AEsh' and v.idx['ALDR'][0][:4]==b'ANdr'
    def num(id,f,n):
        m=v.find(id,f,n)
        if not m:return fallback[id,f,n]
        return round(struct.unpack_from('<i' if m[1]==0 else '<f',m[2],8)[0],4)
    result={}
    result['E00Z','utub',0]=(
        '|cffffcc00Akama|r  -  Ranged hero killer  -  Hard|n'
        'Shadow Step, Shadow Strike and Life Drain.|n|n'
        '|cffffcc00Veil of Silence|r follows Akama for 15 seconds, silencing and slowing nearby enemies.|n|n'
        'Start with Life Drain to heal while fighting enemy heroes.|n'
        '|cffffcc00Attacks ground and air units.|r')
    for id in ('A0LH','ALDR'):
        ranks=range(1,7)
        def series(f):return ' / '.join(f'{num(id,f,n):g}' for n in ranks)
        for n in ranks:
            x=lambda f:format(num(id,f,n),'g')
            if id=='A0LH':
                assert x('adur')==x('ahdu')=='7.5' and x('acas')=='2.5' and x('Esh2')=='0.75'
                msg=(f"Deals {x('Esh5')} damage on impact and {x('Esh1')} every 2.5 seconds for 7.5 seconds. "
                     'The target moves 75% slower at first and regains speed over time. Units and heroes have the same duration.')
            else:
                assert x('Ndr3')=='0.1' and x('adur')=='5'
                msg=(f"Channel to drain {x('Ndr1')} life and {x('Ndr2')} mana from an enemy every 0.1 seconds. "
                     f"Lasts up to 5 seconds on units and {x('ahdu')} seconds on heroes. "
                     'Akama heals for an extra 20% of life stolen, up to his maximum health.|n'
                     f"On an ally, transfer {x('Ndr4')} life and {x('Ndr5')} mana per second.")
            result[id,'aub1',n]=msg+f"|nMana {x('amcs')}  •  Cooldown {x('acdn')}s  •  Cast range {x('aran')}"
        if id=='A0LH':
            learn=('Poisons a unit or hero for 7.5 seconds. The initial 75% movement slow wears off gradually.|n'
                   f"Impact damage  {series('Esh5')}|nDamage every 2.5s  {series('Esh1')}")
        else:
            learn=('Channel to steal life and mana from an enemy every 0.1 seconds. '
                   'Akama heals for an extra 20% of life stolen, up to his maximum health.|n'
                   f"Life per tick  {series('Ndr1')}|nMana per tick  {series('Ndr2')}|n"
                   f"Lasts up to 5s on units. Hero duration (s)  {series('ahdu')}|n"
                   f"Ally life given per second  {series('Ndr4')}|nAlly mana given per second  {series('Ndr5')}")
        result[id,'arut',0]=learn+f"|nMana cost  {series('amcs')}|nCooldown (s)  {series('acdn')}|nRange  {series('aran')}"
    return result

def strings(a):
    tips=tooltips(a)
    u=Objects(a.read('war3mapSkin.w3u'),False)
    ab=Objects(a.read('war3mapSkin.w3a'),True)
    replacements={}
    for key,tip in tips.items():
        ref=(u if key[0]=='E00Z' else ab).string(*key)
        assert ref.startswith('TRIGSTR_')
        replacements[int(ref[8:])]=tip.encode()
    assert len(replacements)==15
    w=a.read('war3map.wts')
    original={int(m[1]):m[2] for m in WTS.finditer(w)}
    # Historical unused copies also contain the old Life Drain routing text.
    for ix,b in original.items():
        if b'His Shadow Clone' in b:
            assert b'20%' in b and ix not in replacements
            replacements[ix]=once(b,b' His Shadow Clone sends its stolen life and the same bonus to Akama once.',b'')
    def change(m):
        ix=int(m[1])
        if ix not in replacements:return m[0]
        pos=m.start(2)-m.start()
        return m[0][:pos]+replacements[ix]+m[0][pos+len(m[2]):]
    w=WTS.sub(change,w)
    assert {int(m[1]):m[2] for m in WTS.finditer(w)}==original|replacements
    for obj in (u,ab):
        for id,(_,mods) in obj.idx.items():
            for f,t,val,_ in mods:
                if t!=3:continue
                ref=val[8 if obj.ext else 0:-1]
                if ref.startswith(b'TRIGSTR_') and int(ref[8:]) in replacements:
                    assert (id,f.decode(),U(val,0) if obj.ext else 0) in tips
    return w,tips

def stage(out,k,base,dll):
    family=FAMILIES[k]
    title=family+' Akama Update'
    path=out/'projects'/k
    src=path/'src'
    src.mkdir(parents=True,exist_ok=True)
    rel=path/'release'/base.name
    rel.parent.mkdir(exist_ok=True)
    shutil.copyfile(base,rel)
    meta=dict(release=base.name,map_type=family,sha256=SHA(rel.read_bytes()))
    (path/'project.json').write_text(json.dumps(meta))
    with Archive(dll,rel) as a:
        j=runtime(a.read('war3map.j').decode(),title)
        w,g=editor(k,a.read('war3map.wct'),a.read('war3map.wtg'),j)
        st,tips=strings(a)
        info=a.read('war3map.w3i')
        data={'war3map.j':j.encode(),'war3map.wct':w,'war3map.wts':st,
              'war3map.w3i':info[:28]+title.encode()+info[info.index(0,28):]}
        if k=='solo':data['war3map.wtg']=g
        for file,b in data.items():(src/file).write_bytes(b)
    return title,tips

def main():
    out=ROOT/'build'/'akama-cleanup'
    out.mkdir(exist_ok=True)
    shutil.copyfile(ROOT/'tools.local.json',out/'tools.local.json')
    dll=json.loads((out/'tools.local.json').read_text())['stormlib']
    build_map.ROOT=out
    titles={}
    common=None
    for k,fam in FAMILIES.items():
        base,=(Path.home()/'Documents/Warcraft III/Maps/Tests'/fam).glob('*.w3x')
        titles[k],tips=stage(out,k,base,dll)
        if common is not None:assert common==tips
        common=tips
    for k,title in titles.items():
        build_map.build(k,title+'.w3x',False)

if __name__=='__main__':
    main()
