"""Prepare Single Draft updates on the complete RC43, RC10, and v84 maps."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import struct
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'tools'))
from map_archive import Archive

PROJECTS = {
    '799x': ('60c317db54d96b054e48bebfb2ab4a9fbe2cb1732eb5904c88a43f77c5103045',
             'Reforged Footmen Frenzy v7.9.9X-rc44 SD'),
    'solo': ('437c0a427f40faaa2b4c5afc82a263190b757c14c8034356a381601ebfcc3059',
             'Solo Foots 1.8-RC11 SD'),
    'ffa': ('16091de2eb82fe4e717b1d4323807fe9ccc3408b49f77e98f3407672709f28f0',
            'FFA Foots v85 SD'),
}
STAGE = ROOT / 'build/sd-hero-pool'


def sha(data):
    return hashlib.sha256(data).hexdigest()


def once(data, old, new):
    if data.count(old) != 1:
        raise ValueError(f'Expected one occurrence of {old[:80]!r}')
    return data.replace(old, new)


def patch_rules(data, project, legacy_editor=False):
    newline = b'\r\n' if b'\r\n' in data else b'\n'
    text = data.replace(b'\r\n', b'\n').decode()
    # Some editor sources predate the separate -ap flag. They use mode 2 for AP.
    mode = 'udg_selected_mode == 3 and not udg_mode_mirror and not udg_mode_debugmode'
    if project != '799x' and not legacy_editor:
        mode += ' and not DraftAllPick'
    helper = ("function SD_HeroExcluded takes integer id returns boolean\n"
              f"    return id == 'HTf1' and {mode}\nendfunction\n\n")
    predicate = 'MF_HeroDisabled' if project == '799x' else 'SoloFootsIsNoMuteHeroType'
    arg = 'id' if project == '799x' else 'heroType'
    declaration = f'function {predicate} takes integer {arg} returns boolean\n'
    text = once(text, declaration, helper + declaration +
                f'    if SD_HeroExcluded({arg}) then\n        return true\n    endif\n')

    if project == '799x':
        text = once(text, "        return 'H043'\n    endif\n    return 'HTf1'",
                    "        return 'H043'\n    elseif SD_HeroExcluded('HTf1') then\n"
                    "        return 'N01L' // Shadow Shifter, also in carry category 16.\n"
                    "    endif\n    return 'HTf1'")
        anchor = '    if udg_numberofSDcategories >= 12 and (raw == SD_TeamCarry(1)'
        text = once(text, anchor, '    if SD_HeroExcluded(raw) then\n        return\n    endif\n' + anchor)
        # Classic shuffles all entries, so filter before the shuffle to keep the slots full.
        spawn = 'call CreateNUnitsAtLoc(1, udg_hero_type[udg_X], Player(PLAYER_NEUTRAL_PASSIVE), GetRectCenter(gg_rct_EXILE), bj_UNIT_FACING)'
        start = text.index('function Trig_Start_SD_Actions takes')
        end = text.index('endfunction', start)
        text = text[:start] + once(text[start:end], '            ' + spawn,
                                   '            if not SD_HeroExcluded(udg_hero_type[udg_X]) then\n'
                                   '                ' + spawn + '\n            endif') + text[end:]

    if project in ('799x', 'solo') and not legacy_editor:
        # Random in Solo samples the stored array directly. Filter before counting/importing.
        old = 'function DraftAddHero takes integer team, integer id returns nothing\n'
        text = once(text, old, old + '    if SD_HeroExcluded(id) then\n        return\n    endif\n')
    if project != '799x' and 'function SoloFootsAltarStockAddPage takes' in text:
        start = text.index('function SoloFootsAltarStockAddPage takes')
        end = text.index('endfunction', start)
        text = text[:start] + once(text[start:end], 'if heroIndex != 0 then',
                                   'if heroIndex != 0 and not SD_HeroExcluded(udg_hero_type[heroIndex]) then') + text[end:]

    return text.encode().replace(b'\n', newline)


def editor_record(wct, project):
    # FFA stores the runtime in the map header. Solo stores its draft code in a trigger.
    if project == 'ffa':
        size_at = wct.index(0, 4) + 1
    else:
        marker = b'function SoloFootsIsNoMuteHeroType takes'
        if wct.count(marker) != 1:
            raise ValueError('Missing or ambiguous Solo draft trigger')
        size_at = wct.rindex(0, 0, wct.index(marker)) - 3
    start = size_at + 4
    end = start + struct.unpack_from('<I', wct, size_at)[0]
    old = wct[start:end]
    if b'function SoloFootsIsNoMuteHeroType takes' not in old:
        raise ValueError('Draft trigger outside the editor record')
    new = patch_rules(old, project, legacy_editor=True)
    return wct[:size_at] + struct.pack('<I', len(new)) + new + wct[end:]


def stage(project, parent):
    expected, title = PROJECTS[project]
    if sha(parent.read_bytes()) != expected:
        raise ValueError(f'Unexpected {project} parent: {parent}')
    config = json.loads((ROOT / 'tools.local.json').read_text())
    with Archive(config['stormlib'], parent) as archive:
        info = archive.read('war3map.w3i')
        previous_title = info[28:info.index(0, 28)]
        title_bytes = title.encode()
        script = patch_rules(archive.read('war3map.j'), project)
        script = once(script, b'call SetMapName("' + previous_title + b'")',
                      b'call SetMapName("' + title_bytes + b'")')
        payloads = {'war3map.j': script,
                    'war3map.w3i': info[:28] + title_bytes + info[28+len(previous_title):],
                    'war3map.wts': once(archive.read('war3map.wts'), previous_title, title_bytes)}
        wct = archive.read('war3map.wct')
        if project == '799x':
            name = 'source_roundtrip/FF_Runtime.j'
            original = archive.read(name.replace('/', '\\'))
            runtime = patch_rules(original, project)
            def record(data):
                return struct.pack('<I', len(data)+1) + data + b'\0'
            payloads[name] = runtime
            payloads['war3map.wct'] = once(wct, record(original), record(runtime))
            manifest = json.loads(archive.read('FF_SOURCE_MANIFEST.json'))
            manifest.update(runtime_sha256=sha(runtime), compiled_source_sha256=sha(script),
                            runtime_functions=manifest['runtime_functions']+1,
                            source_map_sha256=expected, revision=title, engine_playtest=False)
            payloads['FF_SOURCE_MANIFEST.json'] = (json.dumps(manifest, indent=2)+'\n').encode()
        else:
            payloads['war3map.wct'] = editor_record(wct, project)

    folder = STAGE / 'projects' / project
    release = folder / 'release' / parent.name
    release.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(parent, release)
    meta = json.loads((ROOT / 'projects' / project / 'project.json').read_text())
    meta.update(release=parent.name, sha256=expected, source_payloads=len(payloads))
    (folder / 'project.json').write_text(json.dumps(meta, indent=2))
    for name, content in payloads.items():
        target = folder / 'src' / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(content)
    for name in ('Build-Map.ps1', 'tools.local.json', 'tools/build_map.py',
                 'tools/map_archive.py', 'tools/Install-Wc3Map.ps1'):
        target = STAGE / name
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / name, target)
    print(f'Prepared {title}.w3x')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project', choices=PROJECTS)
    parser.add_argument('parent', type=Path)
    args = parser.parse_args()
    stage(args.project, args.parent)
