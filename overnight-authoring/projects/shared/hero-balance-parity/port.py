"""Port the tested 799X hero balance onto the pinned Solo and FFA testers.
Run port.py <solo|ffa> <799x-map> <recipient-map>. The build is staged under build/.
Use --verify to recheck the packaged candidate and retain the predecessor.
"""
from collections import Counter
from copy import deepcopy
from pathlib import Path
import argparse, hashlib, json, re, shutil, struct, subprocess, sys
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
sys.path[:0]=[str(ROOT/'tools'),str(HERE.parent/'combat-hero-sync')]
from map_archive import Archive
from restore_rc6_item_text import dump,parse,strings
from build_map import client_header
from heroes import funcs,refs,normalized,hero_scope,global_defs,FN,STAT
from objects import Tables,StringMap,merge_tables,parts,HIRING,TABLES,asset_payloads
HASH={'799x':'89c7849505bef8e01122b687eaec685f2a931e922280da32f940245b5fe79965','solo':'5ce0c10510aaae12176ba507876778706682f18bc81cf63a404347d136d9e6e6','ffa':'771542d7cf731e6f86c85788179fb5138a9ca59cf048d94228e9f7016ac877e9'}
NAME={'solo':'Solo Foots Hero Balance Parity','ffa':'FFA Foots Hero Balance Parity'}
sha=lambda b:hashlib.sha256(b).hexdigest()
decode=lambda b:b.decode('utf-8-sig').replace('\r\n','\n')
def encode(s,b):return (b'\xef\xbb\xbf' if b.startswith(b'\xef\xbb\xbf') else b'')+s.replace('\n','\r\n' if b'\r\n'in b else '\n').encode()
def active(j,n):return bool(re.search(r'(?:\bcall\s+'+n+r'\s*\(\s*\)|ExecuteFunc\("'+n+r'"\))',j))
def reg(j):return {int(i):v for i,v in re.findall(r"set udg_hero_type\[(\d+)\]\s*=\s*'(....)'",j)}
def runtime(d,t,translate):
    df,tf=funcs(d),funcs(t)
    # Dormant 799X kits are still maintained separately in some variants. They are outside the shared roster.
    sel={n for n in hero_scope(d) if not n.startswith(('TF_','TF33_','TF45_','TF46_','TFP_','DK_','MU_','MQ_','VG_'))}
    sel={n for n in sel if 'Rune_of_AMS' not in n}
    sel|={n for n in df if n.startswith(('AkamaDrain','FFR9_Alchemist')) or n=='InitAkamaDrain'}
    queue=list(sel)
    while queue:
        n=queue.pop()
        for dep in refs(df[n]) & df.keys()-tf.keys()-sel:
            sel.add(dep);queue.append(dep)
    def adapt(n,body):
        body=translate(body)
        if 'AR_MatchBounds' not in tf:body=body.replace('AR_MatchBounds()','GetWorldBounds()')
        if n=='Trig_HERO_Hook_Throw_Actions' and 'sf_foot_exp_group' in t:
            anchor='    call EnableTrigger(gg_trg_HERO_Hook_Loop)'
            assert body.count(anchor)==1
            body=body.replace(anchor,anchor+"\n    if GetSpellAbilityId() == 'A0L3' then\n        call GroupAddUnit(sf_foot_exp_group, udg_temp_unit)\n    endif")
        # Keep the mode's message dispatcher if the recipient uses it.
        if 'SoloFootsDisplayMessageToForce' in tf:body=body.replace('call DisplayTextToForce(', 'call SoloFootsDisplayMessageToForce(')
        if n=='FF_CompactHeroTooltips_Init':
            def exclusive(line):
                return bool(re.search(r"\('ATf(?!d')[A-Za-z0-9]'",line))
            body='\n'.join(x for x in body.splitlines() if not exclusive(x))
            preserved='\n'.join(x for x in tf[n].splitlines() if exclusive(x))
            body=body.replace('endfunction',preserved+'\nendfunction')
        if n=='OM_UpdateBallVisual' and n in tf:
            # Preserve the recipient's existing fog-of-war visibility rule.
            old=next((s for s in tf[n].splitlines() if 'IsUnitInvisible' in s and 'GetLocalPlayer' in s),None)
            if old and old not in body:
                lines=body.splitlines()
                for i,line in enumerate(lines):
                    if 'IsUnitInvisible' in line and 'GetLocalPlayer' in line:lines[i]=old;break
                body='\n'.join(lines)
        return body
    rep={n:adapt(n,df[n]) for n in sel}
    stat='Trig_set_hero_stats_Actions'
    def sr(m):return (re.search(r'(udg_hero_\w+\[\d+\])',m[0])[1],m[0].partition('=')[2].strip())
    rows={}
    for m in STAT.finditer(df[stat]):
        k,v=sr(m);rows.setdefault(k,[]).append(v)
    counts=Counter()
    def stat_edit(m):
        k,v=sr(m);idx=int(k.split('[')[1][:-1])
        if idx not in reg(d) or reg(t).get(idx)!=reg(d)[idx]:return m[0]
        val=rows[k][counts[k]];counts[k]+=1
        return m[0].partition('=')[0]+'='+val
    rep[stat]=STAT.sub(stat_edit,tf[stat])
    init=[]
    def initcalls(src):
        return {a or b for a,b in re.findall(r'(?m)^[ \t]*call\s+(?:(\w+)\s*\(\s*\)|ExecuteFunc\("([^"]+)"\))',src)}
    dc,tc=initcalls(d),initcalls(t)
    for n in sel:
        if n.startswith('InitTrig_') or n in ('InitAkamaDrain','DR_Init','GD_Init','GSI_Init','GTW_Init','GPS_Init','FS_Init','OM_Init'):
            if n in dc and n not in tc:init.append(n)
    retired=['InitTrig_Guardian_Force_Field_Detonate','InitTrig_HERO_Mans_best_friend_Chaos_Bark','InitTrig_HERO_Hook_Throw_Copy','InitTrig_HERO_Hook_Loop_Copy','InitTrig_HERO_break_loop_if_tp_Copy']
    retired=[old for old in retired if old not in dc]
    for n,body in tf.items():
        modified=rep.get(n,body)
        for old in retired:
            if old in modified:
                modified=re.sub(r'(?m)^[ \t]*call '+old+r'\(\)[ \t]*$','',modified)
        if 'call InitTrig_HERO_Yeti_Hibernate()' in modified:
            modified=modified.replace('call InitTrig_HERO_Yeti_Hibernate()', '\n    '.join(['call '+s+'()' for s in sorted(init)]+['call InitTrig_HERO_Yeti_Hibernate()']))
        if modified!=body:rep[n]=modified
    rep={n:b for n,b in rep.items() if n not in tf or normalized(b)!=normalized(tf[n])}
    dg,tg=global_defs(d),global_defs(t)
    used=set(re.findall(r'\b\w+\b','\n'.join(rep.values()))) & dg.keys()
    queue=list(used)
    while queue:
        for dep in set(re.findall(r'\b\w+\b',dg[queue.pop()]))&dg.keys()-used:used.add(dep);queue.append(dep)
    newglobals=[v for k,v in dg.items() if k in used and k not in tg]
    for k in used & tg.keys():
        if k.startswith(('FS_','OM_','GD_','GTW_','GPS_','GSI_','DR_','AkamaDrain')) and dg[k]!=tg[k]:
            t=t.replace(tg[k]+'\n',dg[k]+'\n',1)
    t=re.sub(r'(?m)^endglobals\b',lambda m:'\n'.join(newglobals+['endglobals']),t,count=1)
    # Topologically place private helpers ahead of callers, preserving every unmodified function body.
    bodies={**tf,**rep};order={n:i for i,n in enumerate(bodies)};done=set();pending=set()
    def emit(n):
        if n in done:return ''
        if n in pending:raise ValueError('cyclic function '+n)
        pending.add(n)
        deps=sorted((refs(bodies[n])&bodies.keys())-{n},key=order.get)
        ret=[emit(dep) for dep in deps if dep not in done]
        pending.remove(n);done.add(n)
        return '\n\n'.join(x for x in ret+[bodies[n]] if x)
    result=FN.sub(lambda m:emit(m[1]),t)+'\n\n'+'\n\n'.join(emit(n)for n in bodies if n not in done)+'\n'
    assert all(active(result,n) for n in init)
    return result,sel,sorted(rep),sorted(init),{n:adapt(n,df[n])for n in sel}

def dependencies(D,T,d,t,sel):
    cfg=json.loads((HERE/'dependencies.json').read_bytes());roster={v for i,v in reg(d).items() if reg(t).get(i)==v}
    df=funcs(d);spelltext='\n'.join(df[n] for n in sorted(sel) if n!='FF_CompactHeroTooltips_Init')
    gl=global_defs(d);spelltext+='\n'+'\n'.join(gl[n] for n in sorted(set(re.findall(r'\b\w+\b',spelltext))&gl.keys()))
    troops=set(re.findall(r"set udg_(?:spawn_unit|base_type)\[\d+\]\s*=\s*'(....)'",d+t))
    extras='ANdo A0CD A00P ANs2 A0GR A0GS A0GT n038 n031 n032 n02F n030 ALDR ANic ANlm nlv1 nlv2 A0DT A0DU Asp4 Agh4 A0SA AChz n00L n00J n00Y A0IW o011 n05K ANrf'.split()
    ids=set();queue=list(roster|set(extras)|set(re.findall(r"'([a-zA-Z0-9]{4})'",spelltext)))
    while queue:
        u=queue.pop()
        if u in ids or u in troops or (u not in D.by_id and u not in T.by_id):continue
        ids.add(u);queue.extend(cfg['edges'].get(u,[]))
        for name,(hdr,mods) in D.by_id.get(u,[]):
            if name.endswith('w3u') and u in roster and hdr[:1].isupper():queue.append(hdr[:4].decode())
            for m in mods:
                if m[1]!=3:continue
                if name.endswith('w3u') and m[0] not in [b'uabi',b'uhab',b'udaa']:continue
                if name.endswith('w3a') and not(m[0][:1].isupper() or m[0] in (b'abuf',b'aeff')):continue
                for a in parts(name,m)[1][:-1].split(b','):
                    if re.fullmatch(b'[a-zA-Z0-9]{4}',a):queue.append(a.decode())
    return ids,roster,spelltext

def canon(name,uid,t,w):
    entry=t.entries[name].get(uid)
    if not entry:return None,{}
    header,mods=entry[1];d={}
    for m in mods:
        if name.endswith('w3u') and uid[0].isupper() and m[0] in HIRING:continue
        prefix,v=parts(name,m)
        if m[1]==3 and re.fullmatch(b'TRIGSTR_\\d+\x00',v):v=w.get(int(v[8:-1]),v).replace(b'\r\n',b'\n')
        d[m[0],prefix]=m[1],v
    return (header[:8] if d else None),d

def price(ar):
    base=parse(ar.read('war3map.w3t'),False)
    mods=next(ms for grp in base[1] for h,ms in grp if h[4:8]==b'I002')
    row=next(m for m in mods if m[0]==b'igol')
    return base,row
# Recipient-only item, unit and altar abilities reuse these 799X IDs for unrelated purposes.
# Preserve them under their original IDs, and move only the donor side of the port.
ALIAS={'A0DB':'Az6r','A0DT':'Az6e','A0DU':'Az6f','A0E5':'Az6t','A0EA':'Az6a','A0EM':'Az6m','A0EO':'Az6c','A0GG':'Az6s'}
def namespaces(D,T,key,ds,ts):
    mapping={k:v for k,v in ALIAS.items() if key=='solo' or k in ('A0DT','A0DU','A0E5')}
    assert all(new not in D.by_id and new not in T.by_id and new not in ds and new not in ts for new in mapping.values())
    pattern=re.compile(rb'(?<![0-9A-Za-z_])(' + b'|'.join(k.encode() for k in mapping) + rb')(?![0-9A-Za-z_])')
    def raw(b):return pattern.sub(lambda m:mapping[m[1].decode()].encode(),b)
    def rename():
        from collections import defaultdict
        D.by_id=defaultdict(list)
        for name,entries in D.entries.items():
            for uid,(index,entry) in list(entries.items()):
                header,mods=entry
                if uid in mapping:
                    assert index==1 and header[4:8]==uid.encode()
                    entry[0]=header[:4]+mapping[uid].encode()+header[8:]
                    del entries[uid];entries[mapping[uid]]=index,entry
                for m in mods:
                    if m[1]!=3:continue
                    prefix,v=parts(name,m);m[2]=prefix+raw(v)
                D.by_id[mapping.get(uid,uid)].append((name,entry))
    return mapping,raw,rename

def run(key,reference,parent,verify=False):
    assert sha(reference.read_bytes())==HASH['799x'] and sha(parent.read_bytes())==HASH[key]
    cfg=json.loads((ROOT/'tools.local.json').read_bytes());dst=ROOT/'build'/'hero-balance-parity'/key;dst.mkdir(parents=True,exist_ok=True)
    name=NAME[key];out=dst/(name+'.w3x')
    ar=lambda p,w=False:Archive(cfg['stormlib'],p,w)
    with ar(reference) as don,ar(parent) as tar:
        d=decode(don.read('war3map.j'));before=tar.read('war3map.j');t=decode(before)
        D,T=Tables(don),Tables(tar)
        mapping,raw,rename=namespaces(D,T,key,d,t)
        W=StringMap(raw(don.read('war3map.wts')),tar.read('war3map.wts'))
        translate=lambda s:W.translate(s.encode()).decode() if 'TRIGSTR_' in s else s
        script,sel,changed,hooks,expected=runtime(raw(d.encode()).decode(),t,translate)
        ids,roster,spelltext=dependencies(D,T,d,t,sel)
        rename(); ids={mapping.get(u,u) for u in ids}
        # Record pre-port differences by object and individual field, with WTS resolved.
        differences={}
        for n in TABLES:
            for u in sorted(ids):
                hd,a=canon(n,u,D,W.source);ht,b=canon(n,u,T,W.dest)
                if (hd,a)!=(ht,b):
                    keys=sorted(set(f.decode() for f,p in a.keys()|b.keys() if a.get((f,p))!=b.get((f,p))))
                    differences.setdefault(u,{})[n]=keys
        tarprice=struct.unpack('<i',price(tar)[1][2])[0];donprice=struct.unpack('<i',price(don)[1][2])[0];assert donprice==50000
        if verify:
            report=json.loads(out.with_suffix('.verification.json').read_bytes())
            assert report['sha256']==sha(out.read_bytes())
            with ar(out) as test:
                O=Tables(test);outstrings=strings(test.read('war3map.wts'));j=decode(test.read('war3map.j'));f=funcs(j);origf=funcs(t)
                for n in TABLES:
                    for u in ids:assert canon(n,u,D,W.source)==canon(n,u,O,outstrings),(key,n,u)
                    for u in (O.entries[n].keys()|T.entries[n].keys())-ids:
                        assert O.entries[n].get(u)==T.entries[n].get(u),(key,n,u,'out-of-scope')
                for n,body in expected.items():assert normalized(f[n])==normalized(body),(key,n)
                assert reg(t)==reg(j) and all(active(j,n) for n in hooks) and active(j,'InitAkamaDrain')
                for n in ['SoloFootsTakeTavernHero','SoloFootsIsNoMuteHeroType','Trig_set_spawn_variables_Actions']:
                    if n in origf:assert f[n]==origf[n],n
                for old,new in mapping.items():
                    for tbl in TABLES:
                        assert T.entries[tbl].get(old)==O.entries[tbl].get(old),(key,old,'legacy ID changed')
                    assert new in O.by_id and old in T.by_id,(key,old,new)
                olditems,oldrow=price(tar);oldrow[2]=struct.pack('<i',donprice)
                assert dump(olditems)==test.read('war3map.w3t'),'all other item effects must survive'
                assert struct.unpack('<i',price(test)[1][2])[0]==donprice
                assert "AddSpecialEffectTarget(" in f['Trig_HERO_Death_Wards_Actions'] and 'AkamaDrainClear' in f['Trig_Akama_Shadow_Clone_Destroy_Clone_Actions']
                assert normalized(f['Trig_set_hero_stats_Actions'])==normalized(funcs(script)['Trig_set_hero_stats_Actions'])
            print(key,'packed parity verified',len(roster),'registered hero types',len(ids),'objects',len(sel),'functions',flush=True);return
        assets=merge_tables(D,T,ids,W)
        assets.update(re.findall(r'"([^"\n]+\.(?:blp|mdx|mdl|tga|dds|wav|mp3))"',spelltext,re.I))
        data=asset_payloads(don,tar,assets)
        data.update({n:dump(T.data[n]) for n in TABLES})
        base,row=price(tar);row[2]=struct.pack('<i',donprice);data['war3map.w3t']=dump(base)
        info=tar.read('war3map.w3i');data['war3map.w3i']=info[:28]+name.encode()+info[info.index(0,28):]
        script=re.sub(r'call SetMapName\("[^"]*"\)',lambda m:'call SetMapName("'+name+'")',script)
        data['war3map.wts']=W.finish();data['war3map.j']=encode(script,before)
        def old(n):
            try:return tar.read(n)
            except KeyError:return None
        data={n:b for n,b in data.items() if old(n)!=b}
        entries=set(tar.names())|{str(p.relative_to(ROOT/'projects'/key/'src'))for p in (ROOT/'projects'/key/'src').rglob('*')if p.is_file()}
        header,wrapped=client_header(key,data['war3map.w3i'],data.get('war3map.wts',tar.read('war3map.wts')),parent)
    for n,b in data.items():
        p=dst/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
    compile=subprocess.run([cfg['pjass'],cfg['common_j'],cfg['blizzard_j'],str(dst/'war3map.j')],capture_output=True)
    (dst/'compile.log').write_bytes(compile.stdout+compile.stderr)
    if compile.returncode:raise RuntimeError((compile.stdout+compile.stderr).decode(errors='replace')[-2200:])
    candidate=dst/'candidate.w3x'
    with parent.open('rb') as src,candidate.open('wb') as dest:
        if wrapped:src.seek(512)
        dest.write(header);shutil.copyfileobj(src,dest)
    with ar(candidate,True) as pack:
        for n in data:pack.add(n,dst/n)
    checked=0
    with ar(candidate) as pack,ar(parent) as prev:
        for n,b in data.items():assert pack.read(n)==b,n
        for n in entries:
            if n in data or n.startswith('('):continue
            try:prior=prev.read(n)
            except KeyError:continue
            assert pack.read(n)==prior,n
            checked+=1
    assert checked>1100 and candidate.read_bytes()[:512]==header
    candidate.replace(out)
    report=dict(private_donor_ids=mapping,map=out.name,sha256=sha(out.read_bytes()),reference_sha256=HASH['799x'],previous=parent.name,previous_sha256=HASH[key],registered_heroes=len(roster),verified_objects=len(ids),changed_objects=differences,checked_functions=len(sel),changed_functions=changed,new_registration=hooks,ring_previous_gold=tarprice,changed_entries=sorted(data),unchanged_entries_checked=checked)
    out.with_suffix('.verification.json').write_text(json.dumps(report,indent=2));print(key,len(differences),'object differences;',len(changed),'changed functions;',checked,'untouched entries checked',flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('key',choices=NAME);p.add_argument('reference',type=Path);p.add_argument('parent',type=Path);p.add_argument('--verify',action='store_true');a=p.parse_args()
    run(a.key,a.reference,a.parent,a.verify)



