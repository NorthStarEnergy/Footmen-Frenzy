"""Stage and verify 799X's single custom-text World Editor trigger.

Use the installed 799X predecessor, not the older repository release. Never
modify the predecessor. Reconstruct a save-style JASS script using only the
two WCT records for gameplay and the native map scaffolding for the rest.
"""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
from map_archive import Archive

ROOT=Path(__file__).resolve().parents[1]
BUILD=ROOT/'build/editor-bounty-sync'
FOLDER=BUILD/'projects/799x'
TITLE='799X Editor Sync'
CFG=json.loads((ROOT/'tools.local.json').read_bytes())
HASH=lambda b:hashlib.sha256(b).hexdigest()
RX=re.compile(r'(?ms)^function (\w+) takes\b.*?^[ \t]*endfunction\b[ \t]*')
DEC=re.compile(r'^[ \t]*(?:constant[ \t]+)?\w+[ \t]+(?:array[ \t]+)?(\w+)\s*(?:=.*)?$')
HEADER='// 799X custom trigger source. Keep JassHelper enabled.\n'
NOTE='799X Editor Sync. Custom globals and FF Runtime contain the playable gameplay script. World Editor generates the standard map scaffold. Keep JassHelper enabled.'

def once(s,a,b):
    assert s.count(a)==1,(str(a)[:90],s.count(a))
    return s.replace(a,b)

def unpack(w):
    assert w[:8]==struct.pack('<II',0x80000004,1)
    i=w.index(0,8)+1
    rows=[]
    while i<len(w):
        n,=struct.unpack_from('<I',w,i);i+=4
        v=w[i:i+n];assert len(v)==n and v.endswith(b'\0') and b'\0' not in v[:-1]
        rows.append(v[:-1].decode());i+=n
    assert len(rows)==2 and i==len(w)
    return w[8:w.index(0,8)],rows

def pack(rows):
    data=[s.encode()+b'\0' for s in rows]
    return struct.pack('<II',0x80000004,1)+NOTE.encode()+b'\0'+b''.join(struct.pack('<I',len(b))+b for b in data)

def functions(s):
    ms=list(RX.finditer(s))
    result={m[1]:m[0] for m in ms}
    assert len(ms)==len(result)==len(re.findall(r'(?m)^function ',s))
    return result

def native(n):
    return bool(re.fullmatch(r'(?:main|config|InitGlobals|InitSounds|CreateRegions|CreateCameras|'
        r'InitUpgrades(?:_Player\d+)?|Create(?:UnitsForPlayer\d+|BuildingsForPlayer\d+|NeutralPassive(?:Buildings)?|PlayerBuildings|PlayerUnits|AllUnits)|'
        r'ItemTable\d+_DropItems|InitCustomPlayerSlots|InitCustomTeams|InitAllyPriorities|InitCustomTriggers)',n))

def split_globals(j):
    g=re.search(r'(?ms)^globals\n(.*?)^endglobals\b',j)[1]
    # The editor owns the rectangles, sounds, cameras, preplaced units and
    # its one GUI trigger handle. All other gg_trg_* are custom JASS.
    auto=[];custom=[]
    for line in g.splitlines():
        m=DEC.match(line)
        is_native=m and (m[1].startswith(('gg_rct_','gg_snd_','gg_cam_','gg_unit_')) or m[1]=='gg_trg_FF_Runtime')
        (auto if is_native else custom).append(line)
    assert len(auto)==166 and any('udg_Pounce_Damage' in s for s in custom)
    return '\n'.join(auto),'\n'.join(custom)

def decls(g):
    r={}
    for l in g.splitlines():
        s=l.strip()
        if not s or s.startswith('//') or s in ('globals','endglobals'):continue
        m=DEC.match(l.split('//',1)[0]);assert m and m[1] not in r,l
        r[m[1]]=l.strip()
    return r

def payouts(j):
    s=functions(j)['Trig_set_spawn_variables_Actions']
    def table(key,fmt=r'\d+'):
        vs=re.findall(r'(?m)^set '+key+r'\[(\d+)\]=('+fmt+r')\s*$',s)
        return {int(i):v for i,v in vs}
    unit=table('udg_spawn_unit',r"'\w{4}'")
    ts=[table('udg_unit_bounty_'+f) for f in ['base','num_dice','dice_sides']]
    gold=lambda i:tuple(int(t[i]) for t in ts)
    return {i:(u,gold(i)) for i,u in unit.items()}

def patch_game(j):
    values=payouts(j);pairs=[]
    f=functions(j)['Trig_set_spawn_variables_Actions'];new=f
    for dst in range(26,51):
        u,v=values[dst]
        src,=[i for i in range(26) if values[i][0]==u]
        p=values[src][1]
        for field,a,b in zip(('base','num_dice','dice_sides'),v,p):
            if a!=b:
                target='set udg_unit_bounty_'+field+'['+str(dst)+']='
                new,n=re.subn(r'(?m)^'+re.escape(target+str(a))+r'$',target+str(b),new)
                assert n==1
        if p!=v:pairs.append((u.strip("'"),src,dst,v,p))
    assert len(pairs)==19
    j=once(j,f,new)
    # World Editor generates main and calls the enabled FF Runtime trigger
    # exactly once. Keep the pre-trigger and post-trigger order by bringing
    # the four hand-injected calls into that same synchronous entry point.
    f=functions(j)
    main=f['main']
    start=main.index('    set FF_DraftPageClick')
    end=main.index('    call FF_MapInit()')+len('    call FF_MapInit()')
    calls=main[start:end]
    assert [l.strip() for l in calls.splitlines()][1:]==['call FF_EarlyInit()','call InitCustomTriggers()','call FF_Init()','call FF_MapInit()']
    assert f['InitCustomTriggers'].splitlines()[1:-1]==['    call InitTrig_FF_Runtime()']
    wrapper='function InitTrig_FF_Runtime takes nothing returns nothing\n'+calls.replace('call InitCustomTriggers()','call FF_Editor_GameplayInit()')+'\nendfunction'
    j=once(j,f['InitTrig_FF_Runtime'],f['InitTrig_FF_Runtime'].replace('function InitTrig_FF_Runtime ','function FF_Editor_GameplayInit '))
    # Put the two short dispatch functions after all referenced functions.
    j=once(j,f['InitCustomTriggers'],'')
    j=once(j,main,wrapper+'\n\n'+f['InitCustomTriggers']+'\n\n'+main[:start]+'    call InitCustomTriggers()'+main[end:])
    j,n=re.subn(r'call SetMapName\("[^"\n]*"\)',f'call SetMapName("{TITLE}")',j);assert n==1
    return j,pairs

def editor_records(j):
    auto,custom=split_globals(j)
    # Preserve custom comments as well as definitions. Remove only the
    # self-contained editor-generated functions from the function section.
    body=j[re.search(r'(?m)^endglobals\b',j).end():]
    body=RX.sub(lambda m:'' if native(m[1]) else m[0],body)
    return [HEADER+'globals\n'+custom+'\nendglobals\n',HEADER+body]

def save_model(j,rows):
    auto,_=split_globals(j)
    g,body=rows
    gs=re.search(r'(?ms)^globals\n(.*?)^endglobals\b',g)[1]
    expected=functions(j)
    cf=functions(body)
    assert cf=={k:v for k,v in expected.items() if not native(k)}
    expected_g=re.search(r'(?ms)^globals\n(.*?)^endglobals\b',j)[1]
    assert set(decls(auto)).isdisjoint(decls(gs)) and {**decls(auto),**decls(gs)}==decls(expected_g)
    # Native placement, setup, configuration and main come from the map.
    # Do not fill gaps with any playable gameplay function or global.
    front=[v for k,v in expected.items() if native(k) and k not in ('main','config','InitCustomTriggers')]
    tail=[expected[k] for k in ('InitCustomTriggers','main','config')]
    rebuilt='globals\n'+auto+'\n'+gs+'\nendglobals\n\n'+'\n\n'.join(front+[body]+tail)+'\n'
    assert functions(rebuilt)==expected
    return rebuilt

def compiler_test(j,rows):
    """Cross-compile two independent inputs using the shipped editor compiler."""
    tmp=BUILD/'compiler'
    tmp.mkdir(exist_ok=True)
    origin=Path('C:/Program Files (x86)/Warcraft III/_retail_/x86_64/JassHelper')
    for f in ('jasshelper.exe','pjass.exe','sfmpq.dll','jasshelper.conf'):
        shutil.copyfile(origin/f,tmp/f)
    for f,k in [('common.j','common_j'),('Blizzard.j','blizzard_j')]:shutil.copyfile(CFG[k],tmp/f)
    auto,_=split_globals(j)
    regen=save_model(j,rows)
    regen=re.sub(r'(?ms)^globals\n.*?^endglobals',lambda _: 'globals\n'+auto+'\nendglobals',regen,count=1)
    regen=once(regen,rows[1],rows[0]+'\n'+rows[1])
    compiled=[]
    tok=re.compile(r'''"(?:\\.|[^"\\])*"|'[^']*'|//[^\n]*|\w+|[^\s]''')
    for side,s in [('runtime',j),('editor',regen)]:
        src,dst=side+'-input.j',side+'-checked.j'
        (tmp/src).write_bytes(s.encode())
        # Compile to a fresh path so a stale output cannot satisfy the check.
        if (tmp/dst).exists():(tmp/dst).unlink()
        subprocess.run([str(tmp/'jasshelper.exe'),'--scriptonly','common.j','Blizzard.j',src,dst],cwd=tmp,timeout=120,check=True)
        subprocess.run([CFG['pjass'],CFG['common_j'],CFG['blizzard_j'],str(tmp/dst)],timeout=120,check=True)
        s=(tmp/dst).read_text('utf8')
        g=decls(re.search(r'(?ms)^globals\n(.*?)^endglobals',s)[1])
        fs=functions(s)
        norm=lambda t:[m[0] for m in tok.finditer(t) if not m[0].startswith('//')]
        compiled.append(({k:norm(v) for k,v in fs.items()},{k:norm(v) for k,v in g.items()}))
    assert compiled[0]==compiled[1]
    return dict(compiled_functions=len(compiled[0][0]),compiled_globals=len(compiled[0][1]),
                editor_owned_functions=len(functions(rows[1])),actual_editor_save=False,
                comparison='All executable tokens in each function and all named global declarations and initializers')

def stage():
    base,=(Path.home()/'Documents/Warcraft III/Maps/Tests/799X').glob('*.w3x')
    assert base.name!=TITLE+'.w3x'
    original=base.read_bytes()
    assert original==(base.parents[2]/'799X'/base.name).read_bytes()
    with Archive(CFG['stormlib'],base) as a:
        prior=a.read('war3map.j').decode()
        j,pairs=patch_game(prior)
        rows=editor_records(j);wct=pack(rows)
        assert unpack(wct)[1]==rows
        old,_=unpack(a.read('war3map.wct'))
        g=a.read('war3map.wtg')
        assert g.count(b'FF Runtime\0')==1 and struct.unpack_from('<6I',g,len(g)-24)==(1,1,0,0,33554434,0)
        g=once(g,old+b'\0',NOTE.encode()+b'\0')
        w=a.read('war3map.w3i');w=w[:28]+TITLE.encode()+w[w.index(0,28):]
    regenerated=save_model(j,unpack(wct)[1])
    for key in ('src','release'):(FOLDER/key).mkdir(parents=True,exist_ok=True)
    (FOLDER/'release'/base.name).write_bytes(original)
    (FOLDER/'project.json').write_text(json.dumps(dict(map_type='799X',release=base.name,sha256=HASH(original))))
    for f,v in [('war3map.j',j.encode()),('war3map.wct',wct),('war3map.wtg',g),('war3map.w3i',w)]:
        (FOLDER/'src'/f).write_bytes(v)
    (BUILD/'save-model.j').write_bytes(regenerated.encode())
    (BUILD/'pairs.json').write_text(json.dumps(pairs))
    print(base.name,HASH(original),len(pairs),'bounties;',len(functions(rows[1])),'editor-owned functions')

def verify(out):
    base=json.loads((FOLDER/'project.json').read_bytes())
    with Archive(CFG['stormlib'],out) as a, Archive(CFG['stormlib'],FOLDER/'release'/base['release']) as old:
        orig=old.read('war3map.j').decode()
        j=a.read('war3map.j').decode()
        assert patch_game(orig)[0]==j
        h,rows=unpack(a.read('war3map.wct'))
        assert h==NOTE.encode() and rows==editor_records(j)
        assert a.read('war3map.wtg').count(NOTE.encode()+b'\0')==1
        regen=save_model(j,rows)
        assert (BUILD/'save-model.j').read_bytes()==regen.encode()
        out_stats=payouts(j)
        for i in range(26,51):
            src,=[k for k in range(26) if out_stats[k][0]==out_stats[i][0]]
            assert out_stats[src]==out_stats[i]
        assert set(payouts(orig))==set(out_stats)
        for k in range(26):assert out_stats[k]==payouts(orig)[k]
        for name in ('war3map.wts','war3map.w3u','war3mapSkin.w3u','war3map.w3a','war3mapSkin.w3a','war3mapUnits.doo'):
            assert a.read(name)==old.read(name)
    subprocess.run([CFG['pjass'],CFG['common_j'],CFG['blizzard_j'],str(BUILD/'save-model.j')],check=True)
    report=compiler_test(j,rows)
    report.update(output=out.name,sha256=HASH(out.read_bytes()),pairs_checked=25,pairs_corrected=19)
    (BUILD/'editor-parity.json').write_text(json.dumps(report,indent=2))
    print('Packed editor save model and startup dispatch verified.',HASH(out.read_bytes()))

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--verify',type=Path)
    args=p.parse_args()
    if args.verify:verify(args.verify)
    else:stage()
