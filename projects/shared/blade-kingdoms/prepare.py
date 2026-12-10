"""Apply gameplay fixes to the preserved blackjack-table builds."""
import hashlib
import json
import re
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT/'tools'))
from map_archive import Archive
from restore_rc6_item_text import parse, dump

stage = ROOT/'build/blade-kingdoms/final'
maps = Path.home()/'Documents/Warcraft III/Maps'
config = json.loads((ROOT/'tools.local.json').read_text())

def replace_fn(s,name,edit):
    pat=r'(?ms)^function '+name+r' takes .*?^endfunction'
    return re.sub(pat,lambda m:edit(m[0]),s,count=1)

def decl(s,k):
    new='hashtable BladeState=InitHashtable()\n'
    if k=='799x':
        new+='boolean array RandomTaken\n'
    if k=='ffa':
        new+='timer array SKWarning\ninteger array SKWarningKing\n'
    return s.replace('\nendglobals','\n'+new+'endglobals',1)

def source(s,k):
    if 'function Trig_HERO_Throw_Glaive_Actions takes' in s:
        a=s.index('function Trig_HERO_Throw_Glaive_Actions takes')
        b=s.index('function InitTrig_HERO_Throw_Glaive takes',a)
        s=s[:a]+(HERE/'blade.j').read_text()+'\n'+s[b:]
        a=s.index('function Trig_HERO_Throw_Glaive_Loop_',a)
        b=s.index('endfunction',s.index('function InitTrig_HERO_Throw_Glaive_Loop takes',a))+11
        s=s[:a]+s[b:]
        s=re.sub(r'(?m)^\s*call InitTrig_HERO_Throw_Glaive_Loop\(\)','',s)
    if k=='799x':
        def random(f):
            f=f.replace('or FFR_Allowed(team, i)','or (not RandomTaken[team*128+i] and FFR_Allowed(team, i))')
            return f.replace('call FF_GiveRandomBoots(hero)','''if not udg_mode_debugmode then
                    set RandomTaken[team*128+index]=true
                    set i=1
                    loop
                        exitwhen i>DraftCount[team]
                        if DraftPool[team*256+i]==udg_hero_type[index] then
                            set DraftTaken[team*256+i]=true
                        endif
                        set i=i+1
                    endloop
                endif
                call FF_GiveRandomBoots(hero)''')
        s=replace_fn(s,'FFRandom_Pick',random)
        s=s.replace('set DraftTaken[team*256+i] = true','set DraftTaken[team*256+i] = true\n                set RandomTaken[team*128+FFR_Index(id)]=true')
    else:
        def fair(f):
            stride=re.search(r'teamIndex\s*\*\s*(\d+)',f)[1]
            return f.splitlines()[0]+"""
    local integer i=1
    local integer chosen=0
    local integer count=0
    local integer offset=teamIndex*STRIDE
    loop
        exitwhen i>udg_total_hero_count
        if not udg_solo_tavern_hero_used[offset+i] and udg_hero_type[i]!=0 and not SoloFootsIsNoMuteHeroType(udg_hero_type[i]) and (category==0 or category==udg_hero_category[i]) then
            set count=count+1
            if GetRandomInt(1,count)==1 then
                set chosen=i
            endif
        endif
        set i=i+1
    endloop
    if chosen!=0 then
        set udg_solo_tavern_hero_used[offset+chosen]=true
    endif
    return chosen
endfunction""".replace('STRIDE',stride)
        s=replace_fn(s,'SoloFootsTakeTavernHero',fair)
    if k=='solo':
        s=replace_fn(s,'Trig_altar_hero_stock_Actions',lambda f:f.replace('call SoloFootsApplyAltarHeroStats(sold)','call SoloFootsApplyAltarHeroStats(sold)\n            call GroupAddUnit(sf_foot_exp_group,sold)'))
    if k=='ffa' and 'function SKHillIncome takes' in s:
        s=replace_fn(s,'SKHillIncome',lambda f:f[:f.index('    local integer row')]+'''    local integer payout
    if not SKActive(owner) then
        call TriggerExecute(gg_trg_KOTH_Set_Neutral_Hill)
        return
    endif
    set king=SKKing[owner]
    set payout=IMinBJ(udg_KOTH_Gold_Rewarded,udg_KOTH_Gold_Remaining)
    call AdjustPlayerStateBJ(payout,Player(king-1),PLAYER_STATE_RESOURCE_GOLD)
'''+f[f.index('    set udg_KOTH_Team_Number'):])
        s=s.replace('set udg_KOTH_Team_Number=S8Team(SKKing[GetConvertedPlayerId(udg_KOTH_Player)])','set udg_KOTH_Team_Number=S8Team(SKKing[GetConvertedPlayerId(udg_KOTH_Player)])\n            set udg_KOTH_Player=Player(SKKing[GetConvertedPlayerId(udg_KOTH_Player)]-1)')
        s=replace_fn(s,'SKSync',lambda f:re.sub(r'        if SKActive\(pn\) then\n            set g=CreateGroup\(\).*?        endif\n','',f,flags=re.S).replace('set udg_KOTH_Team_Number=S8Team(SKKing[hillOwner])','''set udg_KOTH_Team_Number=S8Team(SKKing[hillOwner])
            if SKKing[hillOwner]!=hillOwner then
                set udg_KOTH_Player=Player(SKKing[hillOwner]-1)
                call SetUnitOwner(udg_KOTH_Hill,udg_KOTH_Player,true)
                call TriggerExecute(gg_trg_KOTH_Update_Text)
            endif'''))
        s=s.replace('function SKCapture takes', (HERE/'recall.j').read_text()+'\nfunction SKCapture takes')
        s=replace_fn(s,'SKCapture',lambda f:f.replace('set SKCaptures[newKing]=','call SKHome(victim,true)\n    set SKCaptures[newKing]='))
        s=s.replace('set b=CreateUnit(Player(pn-1), SKBaseType','call SKHome(pn,false)\n                    set b=CreateUnit(Player(pn-1), SKBaseType')
        s=s.replace('                    set udg_base[pn]=b','''                    if b==null then
                        set SKRespawnIn[pn]=1
                    else
                    call SetUnitX(b,SKBaseX[pn])
                    call SetUnitY(b,SKBaseY[pn])
                    set udg_base[pn]=b''').replace('set udg_unit_production[pn]=SKProduction[pn]','set udg_unit_production[pn]=SKProduction[pn]\n                    endif')
        s=s.replace('set SKDefected[pn]=true','set SKDefected[pn]=true',1)
        s=s.replace('function SKDefect takes','function SKFinishDefection takes')
        s=s.replace('function SKCommand takes', (HERE/'defect.j').read_text()+'\nfunction SKCommand takes')
        s=s.replace('and not SKDefected[pn]\n','and not SKDefected[pn] and SKWarning[pn]==null\n')
        s=replace_fn(s,'SKCapture',lambda f:f.replace('set SKCaptures[newKing]=','set SKWarningKing[victim]=0\n    set SKCaptures[newKing]='))
        s=s.replace('A neutral or allied kill does not capture you.")','A neutral or allied kill does not capture you.")\n        if udg_mode_koth and udg_KOTH_Player==Player(victim-1) then\n            call TriggerExecute(gg_trg_KOTH_Set_Neutral_Hill)\n            call TriggerExecute(gg_trg_KOTH_Reset_Hill)\n        endif')
    return s

def transform(raw,fn):
    s=fn(raw.decode().replace('\r\n','\n'))
    return (s.replace('\n','\r\n') if b'\r\n' in raw else s).encode()

def sha(data): return hashlib.sha256(data).hexdigest()
def record(b): return struct.pack('<I',len(b)+1)+b+b'\0'

def prepare(k):
    oldroot=ROOT/'build/blackjack-watch'
    report,=(oldroot/'build'/k).glob('*.verification.json')
    report=json.loads(report.read_text())
    meta=json.loads((ROOT/'projects'/k/'project.json').read_text())
    parent,=(maps/'Tests'/meta['map_type']).glob('*.w3x')
    assert report['verified'] and sha(parent.read_bytes())==report['sha256']
    title=parent.stem.replace('rc49','rc50').replace('RC20','RC21').replace('v89','v90').replace('Blackjack Tables','Blade Rework')
    assert title!=parent.stem
    folder=stage/'projects'/k
    (folder/'release').mkdir(parents=True,exist_ok=True)
    shutil.copyfile(parent,folder/'release'/parent.name)
    meta.update(release=parent.name,sha256=report['sha256'])
    with Archive(config['stormlib'],parent) as arc:
        raw=arc.read('war3map.j')
        script=transform(raw,lambda s:source(decl(s,k),k)).replace(parent.stem.encode(),title.encode())
        wts=arc.read('war3map.wts').replace(parent.stem.encode(),title.encode())
        wts=re.sub(rb'Throws out a Boomerang that deals varying damage and lowers the armor of all units hit, can hit a target multiple times',b'Throws a blade that hits each enemy once outbound and once returning. Damage per pass: 36/54/96/117/147/177. Nearby enemies lose armor.',wts,flags=re.I)
        files={'war3map.j':script,'war3map.w3i':arc.read('war3map.w3i').replace(parent.stem.encode(),title.encode()),'war3map.wts':wts}
        for name in ('war3map.w3a','war3mapSkin.w3a'):
            original=arc.read(name)
            obj=parse(original,True)
            assert dump(obj)==original
            for table in obj[1]:
                for ids,mods in table:
                    if ids[4:8]==b'A0M9':
                        for mod in mods:
                            if mod[0] in (b'Ucs1',b'Ucs2'):
                                mod[2]=mod[2][:8]+bytes(4)
            updated=dump(obj)
            if updated!=original:
                files[name]=updated
        files['war3map.wts']=files['war3map.wts'].replace(b'Boomerang Blade can hit a target multiple times!',b'Line up both passes of Boomerang Blade for double damage!')
        if k=='799x':
            manifest=json.loads(arc.read('FF_SOURCE_MANIFEST.json'))
            wct=arc.read('war3map.wct')
            for n,key,fn in [('FF_Runtime.j','runtime',source),('globals.j','globals',decl)]:
                path='source_roundtrip\\'+n
                old=arc.read(path)
                new=transform(old,lambda s:fn(s,k))
                assert wct.count(record(old))==1
                wct=wct.replace(record(old),record(new))
                files[path]=new
                manifest[key+'_sha256']=sha(new)
                if key=='runtime':manifest['runtime_functions']=len(re.findall(rb'(?m)^function ',new))
            manifest.update(compiled_source_sha256=sha(script),source_map_sha256=meta['sha256'],revision=title,engine_playtest=False)
            files['FF_SOURCE_MANIFEST.json']=json.dumps(manifest,indent=2).encode()
            files['war3map.wct']=wct
        if k=='ffa':
            wct=arc.read('war3map.wct')
            i=wct.index(0,4)+1
            old=wct[i+4:i+3+struct.unpack_from('<I',wct,i)[0]]
            files['war3map.wct']=wct.replace(record(old),record(transform(old,lambda s:source(decl(s,k),k))))
    for n,b in files.items():
        f=folder/'src'/n
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_bytes(b)
    meta['source_payloads']=len(files)
    (folder/'project.json').write_text(json.dumps(meta,indent=2))
    return title

if __name__=='__main__':
    for n in ['Build-Map.ps1','tools.local.json','tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1']:
        file=stage/n
        file.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(ROOT/n,file)
    for k in ['799x','solo','ffa']:print(prepare(k))
