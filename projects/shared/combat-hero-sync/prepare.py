"""Apply combat and hero revisions to an exact tester. Builds use the repository Build-Map.ps1."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'tools'))
from map_archive import Archive
from restore_rc6_item_text import dump
from combat import combat_text, spawn_stats
from heroes import funcs, hero_scope, merge_runtime, STAT
from objects import Tables, StringMap, merge_tables, dependency_ids, asset_payloads


def sha(data):
    return hashlib.sha256(data).hexdigest()


def decode(data):
    return data.decode('utf-8-sig').replace('\r\n','\n')


def encode(text, original):
    nl = '\r\n' if b'\r\n' in original else '\n'
    bom = b'\xef\xbb\xbf' if original.startswith(b'\xef\xbb\xbf') else b''
    return bom + text.replace('\r\n','\n').replace('\n',nl).encode()


def update_editor(k, wct, donor, script, reference, parent_hash, title, parent, result, translate):
    def record(data):
        return struct.pack('<I',len(data)+1)+data+b'\0'
    if k=='799x':
        name = r'source_roundtrip\FF_Runtime.j'
        old = parent.read(name)
        new = encode(spawn_stats(decode(old), k),old)
        assert wct.count(record(old))==1
        result[name] = new
        result['war3map.wct'] = wct.replace(record(old),record(new))
        manifest = json.loads(parent.read('FF_SOURCE_MANIFEST.json'))
        manifest.update(revision=title, source_map_sha256=parent_hash,runtime_sha256=sha(new),
                        compiled_source_sha256=sha(script), engine_playtest=False)
        result['FF_SOURCE_MANIFEST.json'] = (json.dumps(manifest,indent=2)+'\n').encode()
    elif k=='ffa':
        pos = wct.index(0,4)+1
        size = struct.unpack_from('<I',wct,pos)[0]
        old = wct[pos+4:pos+3+size]
        assert wct[pos:pos+4+size] == record(old)
        merged, _, _ = merge_runtime(donor,decode(old),translate,editor=True)
        new = encode(spawn_stats(merged, k),old)
        result['war3map.wct'] = wct[:pos]+record(new)+wct[pos+4+size:]
    else:
        # Solo keeps legacy GUI trigger records alongside its newer playable JASS. Preserve
        # the trigger tree and synchronize the editable records that actually own these tables.
        final = funcs(decode(script))
        for marker in (b'set udg_unit_HP[9]',b'set udg_hero_STR_base[1]'):
            pos = wct.index(marker)
            start = wct.rindex(0,0,pos)-3
            end = wct.index(0,pos)
            old = wct[start+4:end]
            assert wct[start:end+1] == record(old)
            text = decode(old)
            if b'HP' in marker:
                # The legacy editable spawners also use pre-rename unit IDs.
                for i,uid in ((17,'ugho'),(44,'ugho'),(23,'ogru'),(27,'ogru')):
                    text = re.sub(rf"(set udg_spawn_unit\[{i}\]\s*=\s*)'\w{{4}}'",rf"\g<1>'{uid}'",text)
                text = spawn_stats(text, k)
            else:
                name = 'Trig_set_hero_stats_Actions'
                text = text.replace(funcs(text)[name],final[name],1)
            wct = wct[:start]+record(encode(text,old))+wct[end+1:]
        result['war3map.wct'] = wct


def prepare(project, current, reference, stage, title):
    cfg = json.loads((ROOT/'tools.local.json').read_text())
    meta = json.loads((ROOT/'projects'/project/'project.json').read_text())
    folder = stage/'projects'/project
    parent_hash = sha(current.read_bytes())
    src = folder/'src'
    result = {}
    with Archive(cfg['stormlib'],current) as parent, Archive(cfg['stormlib'],reference) as donor:
        jass = parent.read('war3map.j')
        ds = decode(donor.read('war3map.j'))
        script = decode(jass)
        old_wts = parent.read('war3map.wts')
        wts = StringMap(donor.read('war3map.wts'),old_wts)
        def translate(text):
            return wts.translate(text.encode()).decode() if 'TRIGSTR_' in text else text
        dest = Tables(parent)
        reference_units = Tables(donor)
        scope = hero_scope(ds)
        changed = []
        if project!='799x':
            script, scope, changed = merge_runtime(ds,script,translate)
        ids, spell_source, roster = dependency_ids(reference_units,ds,scope)
        if project!='799x':
            paths = merge_tables(reference_units,dest,ids,wts)
            paths.update(re.findall(r'"([^"\n]+\.(?:blp|mdx|mdl|tga|dds|wav|mp3))"',spell_source,re.I))
            result.update(asset_payloads(donor,parent,paths))
        dest.combat(project)
        for name,data in dest.data.items():
            result[name] = dump(data)
        info = parent.read('war3map.w3i')
        end = info.index(0,28)
        previous = info[28:end]
        assert not previous.startswith(b'TRIGSTR_')
        script = spawn_stats(script, project)
        result['war3map.j'] = encode(re.sub(r'call SetMapName\("[^"]*"\)',
                                        lambda m:'call SetMapName("'+title+'")',script),jass)
        result['war3map.w3i'] = info[:28]+title.encode()+info[end:]
        misc, skin = (parent.read(n) for n in ('war3mapMisc.txt','war3mapSkin.txt'))
        m,s = combat_text(decode(misc),decode(skin))
        result['war3mapMisc.txt'] = encode(m,misc)
        result['war3mapSkin.txt'] = encode(s,skin)
        update_editor(project,parent.read('war3map.wct'),ds,result['war3map.j'],reference,
                      parent_hash,title,parent,result,translate)
        result['war3map.wts'] = wts.finish().replace(previous,title.encode())
        changed_assets = []
        for name,data in result.items():
            try:
                if parent.read(name)==data:
                    continue
            except KeyError:
                pass
            path = src/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
            changed_assets.append(name)
    release = folder/'release'/current.name
    release.parent.mkdir(parents=True,exist_ok=True)
    if current.resolve()!=release.resolve():
        shutil.copy2(current,release)
    meta.update(release=current.name,sha256=parent_hash,source_payloads=len(changed_assets))
    (folder/'project.json').write_text(json.dumps(meta,indent=2))
    report = dict(project=project,parent=current.name,source_sha256=parent_hash,donor=reference.name,
                  donor_sha256=sha(reference.read_bytes()),title=title,roster=sorted(roster),objects=sorted(ids),
                  hero_functions_changed=changed,payloads=sorted(changed_assets))
    (folder/'combat-sync.json').write_text(json.dumps(report,indent=2))
    for name in ('Build-Map.ps1','tools.local.json','tools/build_map.py','tools/map_archive.py','tools/Install-Wc3Map.ps1'):
        path = stage/name
        path.parent.mkdir(parents=True,exist_ok=True)
        shutil.copy2(ROOT/name,path)
    print(project, title, 'hero IDs',len(roster),'objects',len(ids),'payloads',len(changed_assets))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',choices=('799x','ffa','solo'))
    parser.add_argument('current',type=Path)
    parser.add_argument('reference',type=Path,help='Current 799X hero reference')
    parser.add_argument('stage',type=Path,help='Isolated Build-Map tree for these parent archives')
    parser.add_argument('title')
    args=parser.parse_args()
    prepare(args.project,args.current,args.reference,args.stage,args.title)
