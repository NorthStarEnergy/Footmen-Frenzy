"""Audit a delivered or combined map, reading the effective objects and playable JASS from the MPQ."""
import argparse
from decimal import Decimal
import json
from pathlib import Path
import re
import struct
import sys

from prepare import ROOT, sha, decode
from map_archive import Archive
from build_799x_items_catalog import parse_objects, strings
from objects import HIRING, TABLES, Tables, dependency_ids
from heroes import funcs, hero_scope, STAT, normalized
from combat import ARMOR, ATTACK, HP, SPEED, COOLDOWN, VISIBLE, WRAITH_RANGE, color, unit_fields


def check(project, path, reference, parent=None, stage=None):
    dll = json.loads((ROOT/'tools.local.json').read_text())['stormlib']
    with Archive(dll,path) as arc, Archive(dll,reference) as donor:
        script = decode(arc.read('war3map.j'))
        donor_script = decode(donor.read('war3map.j'))
        current, ref = funcs(script),funcs(donor_script)
        def roster(text):
            return {int(i):v for i,v in re.findall(r"set udg_hero_type\[(\d+)\]\s*=\s*'(\w{4})'",text) if int(i)<=94}
        assert roster(script)==roster(donor_script) and len(roster(script))==94
        ds = strings(donor.read('war3map.wts'))
        ts = strings(arc.read('war3map.wts'))
        ids, _, heroes = dependency_ids(Tables(donor),donor_script,hero_scope(donor_script))
        protected = {x.decode() for x in HIRING}
        for name in TABLES:
            theirs = parse_objects(donor.read(name),ds,name.endswith('w3a'))
            ours = parse_objects(arc.read(name),ts,name.endswith('w3a'))
            for uid in ids:
                expected = theirs.get(uid,{'fields':{}})
                actual = ours.get(uid,{'fields':{}})
                keep = protected if name.endswith('w3u') and uid[0].isupper() else set()
                def fields(row):
                    return {k:v for k,v in row['fields'].items() if k[0] not in keep}
                assert fields(expected)==fields(actual),(project,name,uid)
                if 'parent' in expected:
                    assert expected['parent']==actual['parent'],(name,uid,'parent')
        uf = parse_objects(arc.read('war3map.w3u'),ts)
        assert uf['H043']['fields']['uhab',0]=='A0DL,AFg1,ATfd,AZd1'
        for uid,spell in [('A0DL','Time Warp'),('AFg1','Force Field'),('ATfd','Psionic Recall'),('AZd1','Guardian Shield')]:
            assert re.search(r"BlzSetAbilityTooltip\('"+uid+r"',\s*\""+spell+r' ',current['FF_CompactHeroTooltips_Init'])
        for hook in ('GD_Init','GTW_Init','GPS_Init','TFP_Init','FF_CompactHeroTooltips_Init','DR_Init'):
            assert len(re.findall(r'\bcall\s+'+hook+r'\(\)',script))==1,hook
        assert 'call InitTrig_Guardian_Force_Field_Detonate()' not in script
        assert [normalized(m[0]) for m in STAT.finditer(current['Trig_set_hero_stats_Actions'])] == [
               normalized(m[0]) for m in STAT.finditer(ref['Trig_set_hero_stats_Actions'])]
        if project!='799x':
            registry=set(roster(script).values())
            def blocked(body):
                return set(re.findall(r"'(\w{4})'",body)) & registry
            assert blocked(ref['MF_HeroDisabled'])==blocked(current['SoloFootsIsNoMuteHeroType'])
            assert 'udg_hero_category[heroIndex] > 0' not in current['SoloFootsTakeTavernHero']
        troops = current['Trig_set_spawn_variables_Actions']
        for uid in set(COOLDOWN)|set(SPEED):
            slots = re.findall(r"set udg_spawn_unit\[(\d+)\]\s*=\s*'"+uid+"'",troops)
            assert len(slots)==2,(uid,slots)
            for i in slots:
                reach = WRAITH_RANGE[project] if uid=='ngh2' else 640
                expected = {'HP':HP[uid], 'armor':0,'armor_type':7,'range':reach} if uid in HP else {}
                if uid in COOLDOWN:
                    expected['att_CD']=COOLDOWN[uid]
                for key,value in expected.items():
                    v=re.search(r'set udg_unit_'+key+r'\['+i+r'\]\s*=\s*([\d.]+)',troops)
                    assert v and abs(float(v[1])-value)<1e-6,(project,uid,i,key)
            for field,value in unit_fields(uid, project).items():
                v=uf[uid]['fields'][field,0]
                assert (abs(v-value)<1e-5 if isinstance(value,float) else v==value),(project,uid,field,v)
        misc=decode(arc.read('war3mapMisc.txt'))
        matrix={k:[Decimal(v) for v in entries.split(',')] for k,entries in re.findall(r'^DamageBonus(\w+)=(.+)$',misc,re.M)}
        assert matrix['Normal'][7]==Decimal('1.50')
        skin=decode(arc.read('war3mapSkin.txt'))
        tips=dict(re.findall(r'^((?:ARMOR|DAMAGE)TIP_\w+)=(.*)$',skin,re.M))
        for suffix in ('','_V0C','_V0M'):
            for name,(key,label,rgb) in ATTACK.items():
                lines=tips['DAMAGETIP_'+key+suffix].split('|n')
                assert len(lines)==6 and color(label,rgb) in lines[0]
                for line,i in zip(lines[1:],VISIBLE):
                    assert color(*ARMOR[i][1:]) in line and line.endswith(f'{matrix[name][i]:.0%}')
            assert tips['DAMAGETIP_MELEE'+suffix]==tips['DAMAGETIP_NORMAL'+suffix]
            for i,(key,label,rgb) in enumerate(ARMOR):
                lines=tips['ARMORTIP_'+key+suffix].split('|n')
                assert color(label,rgb) in lines[0] and len(lines)==7 and 'Chaos' not in '|'.join(lines)
                for (name,(_,kind,shade)),line in zip(ATTACK.items(),lines[1:]):
                    assert color(kind,shade) in line and line.endswith(f'{matrix[name][i]:.0%}')
        checked = 0
        if parent and stage:
            folder = stage/'projects'/project
            expected = {str(p.relative_to(folder/'src')).replace('/','\\').casefold() for p in (folder/'src').rglob('*') if p.is_file()}
            with Archive(dll,parent) as old:
                names=set(old.names())|set(json.loads((ROOT/'projects'/project/'source-manifest.json').read_text()))
                names.update(v[1:].decode() for v in old.read('war3map.imp')[8:].split(b'\0') if v)
                for n in names:
                    if n.startswith('(') or n.casefold() in expected:
                        continue
                    try:
                        raw = old.read(n)
                    except KeyError:
                        continue
                    assert arc.read(n)==raw,n
                    checked+=1
        result=dict(project=project,sha256=sha(path.read_bytes()),registered_heroes=len(roster(script)),
                    hero_dependencies_checked=len(ids),troop_spawn_slots=14,tooltip_variants=len(tips),unchanged_entries=checked)
        print(json.dumps(result))
        return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('project',choices=('799x','solo','ffa'))
    p.add_argument('map',type=Path)
    p.add_argument('reference',type=Path)
    p.add_argument('--parent',type=Path)
    p.add_argument('--stage',type=Path)
    args=p.parse_args()
    check(args.project,args.map,args.reference,args.parent,args.stage)
