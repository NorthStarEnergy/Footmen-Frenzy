"""Stage the NorthStar heads-up opponents on the three current casino baselines."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import struct
import sys

FEATURE = Path(__file__).resolve().parent
ROOT = FEATURE.parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
from map_archive import Archive

STAGE = ROOT / 'build/northstar-poker'
BASES = {
    '799x': ('f28dba3ada8e604c64dbac14a3c4e1bb07fec961bb715b05ebb4579e1122f7db',
             'Reforged Footmen Frenzy v7.9.9X-rc43 NorthStar Poker'),
    'solo': ('33c5db9df3e9033796bde9a9c5a59654fb9582965155202dde6fcdea6d6f53b1',
             'Solo Foots 1.8-RC10 NorthStar Poker'),
    'ffa': ('342689a1392c51659a2f4ea66633b9dc02b92a55b143e89a75c9a526930dd24e',
            'FFA Foots v84 NorthStar Poker'),
}


def once(s, old, new):
    if s.count(old) != 1:
        raise ValueError(f'Expected one occurrence of {old[:80]!r}, found {s.count(old)}')
    return s.replace(old, new)


def globals_patch(s, prefix):
    anchor = f'    integer {prefix}PK_Seed ='
    return once(s, anchor, '    integer array NS_Selected\n    integer array NS_Dealt\n'
                '    framehandle array NS_Selector\n    boolean array NS_BoardRank\n' + anchor)


def equity_function():
    rows = json.loads((FEATURE / 'equity.json').read_text())
    assert len(rows) == 3 and all(len(row) == 144 for row in rows)
    lines = ['function NS_Equity takes integer n, integer bucket returns integer',
             '    local string row']
    for n, row in enumerate(rows, 3):
        assert all(0 <= v <= 100 for v in row)
        lines.append({3: '    if n == 3 then', 4: '    elseif n == 4 then', 5: '    else'}[n])
        lines.append('        set row = "' + ''.join(f'{v:03d}' for v in row) + '"')
    return '\n'.join(lines + ['    endif', '    return S2I(SubString(row,bucket*3,bucket*3+3))', 'endfunction'])


def runtime(s, project):
    solo = project == 'solo'
    prefix = 'House' if project == '799x' else ''
    pk = prefix+'PK_'
    policy = (FEATURE / 'policy.j').read_text()
    name, strategy = policy.split('endfunction', 1)
    anchor = 'function '+pk+'Random takes'
    s = once(s, anchor, name+'endfunction\n\n'+anchor)
    strategy = re.sub(r'\bPK_(?!Score5\b)', pk, strategy)
    # Keep the normal action validator as the only way a bot can spend chips.
    bot = '''function PK_Bot takes integer p returns nothing
    local integer x = p*2+1
    local integer top = IMaxBJ(PK_Paid[x],PK_Paid[x-1])
    local integer due = IMinBJ(PK_Stack[x],top-PK_Paid[x])
    local integer pot = PK_Total[x]+PK_Total[x-1]
    local integer move = NS_Move(p,due,pot,BLIND,PK_Random(100))
    local integer target = top+IMaxBJ(PK_LastRaise[p],(pot+due)/2)
    if move == 2 and (PK_Actions[p] >= 4 or PK_Stack[x] <= due or PK_Stack[x-1] <= 0 or (PK_Acted[x] and due < PK_LastRaise[p])) then
        set move = 1
    endif
    ACTION
endfunction'''
    if solo:
        bot = bot.replace('ACTION', 'call PK_Action(p,1,move,IMinBJ(target,PK_Paid[x]+PK_Stack[x]))')
    else:
        bot = bot.replace('    local integer target = top+IMaxBJ(PK_LastRaise[p],(pot+due)/2)\n', '')
        bot = bot.replace('ACTION', 'call PK_Action(p,1,move)')
        anchor = f'        if action == 3 then\n            set target = {pk}Limit(p,seat)'
        s = once(s, anchor, f'        if seat == 1 then\n            set target = target-{pk}LastRaise[p]+IMaxBJ({pk}LastRaise[p],({pk}Total[x]+{pk}Total[y]+due)/2)\n        endif\n'+anchor)
    bot = bot.replace('BLIND', '10' if solo else '2').replace('PK_', pk)
    start = s.index('function '+pk+'Bot takes')
    end = s.index('endfunction', start)+len('endfunction')
    s = s[:start]+equity_function()+strategy+'\n'+bot+s[end:]
    # Place the selector beside Hide Table and outside the card and wager areas.
    anchor = 'set '+pk+'Hide[p] = '+pk+'Button(p,click,'
    indent = '            ' if project != '799x' else '        '
    s = once(s, anchor, 'set NS_Selector[p] = '+pk+'Button(p,click,0.307,-0.018,0.248,"Choose opponent")\n'+indent+anchor)
    if solo:
        s = once(s, 'return "Computer"\n    endif\n    return GetPlayerName(Player(viewer))',
                 'return NS_Name(NS_Dealt[table])\n    endif\n    return GetPlayerName(Player(viewer))')
        s = once(s, '        set PK_Guest[table] = 0\n    elseif table < 0',
                 '        set PK_Guest[table] = 0\n        set NS_Dealt[table] = NS_Selected[v]\n    elseif table < 0')
        s = once(s, '    elseif f == PK_Alternate[v] then', '    elseif f == NS_Selector[v] then\n        set action = "o"\n    elseif f == PK_Alternate[v] then')
        anchor = '        if action == "j" or action == "p" then'
        s = once(s, anchor, '''        if action == "o" and PK_Queue != v+1 then
            set NS_Selected[v] = ModuloInteger(NS_Selected[v]+1,5)
            set PK_Version[v] = PK_Version[v]+1
        elseif action == "j" or action == "p" then''')
        anchor = '    call BlzFrameSetText(PK_Status[v],status)'
        s = once(s, anchor, '''    call CUI_Text(NS_Selector[v],"Opponent > "+NS_Name(NS_Selected[v]))
    call BlzFrameSetVisible(NS_Selector[v],not seated and not waiting and not CAS_ended)
'''+anchor)
    else:
        anchor = f'    set {prefix}PokerBuyIn[p] = CAS_amount[p+1]'
        s = once(s, anchor, '    set NS_Dealt[p] = NS_Selected[p]\n'+anchor)
        anchor = '    elseif clicked == '+pk+'Next[p] and '+pk+'Turn[p] == -1 then'
        s = once(s, anchor, '    elseif clicked == NS_Selector[p] and '+pk+'Turn[p] == -1 and not CAS_ended then\n        set NS_Selected[p] = ModuloInteger(NS_Selected[p]+1,5)\n'+anchor)
        anchor = f'    call BlzFrameSetText({pk}BotLabel[p],"BOT")'
        s = once(s, anchor, f'''    call BlzFrameSetText({pk}BotLabel[p],NS_Name(NS_Dealt[p]))
    if {pk}Hand[p] == 0 then
        call BlzFrameSetText({pk}BotLabel[p],NS_Name(NS_Selected[p]))
    endif
    call CUI_Text(NS_Selector[p],"Opponent > "+NS_Name(NS_Selected[p]))
    call BlzFrameSetVisible(NS_Selector[p],{pk}Turn[p] == -1 and not CAS_ended)''')
        s = once(s, f'{pk}Label(p,0.105,0.090,0.085,0.017,0.91)',f'{pk}Label(p,0.035,0.087,0.215,0.022,0.91)')
        for old, new in [('Computer wins: ', ' wins: '), ('Computer folds. You win', ' folds. You win')]:
            s = once(s, f'{pk}End(p,'+('1,' if 'wins' in old else '0,')+'"'+old+'"',
                     f'{pk}End(p,'+('1,' if 'wins' in old else '0,')+'NS_Name(NS_Dealt[p])+"'+new+'"')
        s = once(s, f'{pk}End(p,1,"You fold. Computer wins")',f'{pk}End(p,1,"You fold. "+NS_Name(NS_Dealt[p])+" wins")')
    return s


def transform(raw, fn):
    text = fn(raw.decode().replace('\r\n', '\n'))
    return (text.replace('\n','\r\n') if b'\r\n' in raw else text).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def stage(project, parent):
    expected, title = BASES[project]
    if digest(parent.read_bytes()) != expected:
        raise ValueError(f'Unexpected {project} parent: {parent}')
    folder = STAGE / 'projects' / project
    release = folder / 'release' / parent.name
    release.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(parent, release)
    for name in ('tools.local.json', 'tools/map_archive.py', 'tools/build_map.py', 'tools/Install-Wc3Map.ps1', 'Build-Map.ps1'):
        (STAGE/name).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT/name, STAGE/name)
    meta = json.loads((ROOT/'projects'/project/'project.json').read_text())
    (folder/'project.json').write_text(json.dumps(dict(map_type=meta['map_type'],branch=meta['branch'],release=parent.name,sha256=expected)))
    prefix = 'House' if project == '799x' else ''
    def patch(s):
        return runtime(globals_patch(s,prefix),project)
    dll = json.loads((ROOT/'tools.local.json').read_text())['stormlib']
    with Archive(dll, parent) as archive:
        info = archive.read('war3map.w3i')
        old = info[28:info.index(0,28)]
        script = transform(archive.read('war3map.j'),patch)
        script = once(script,b'call SetMapName("'+old+b'")',b'call SetMapName("'+title.encode()+b'")')
        wts = archive.read('war3map.wts')
        payloads = {'war3map.j':script,'war3map.w3i':info[:28]+title.encode()+info[28+len(old):],
                    'war3map.wts':once(wts,old,title.encode())}
        if project == '799x':
            editor = archive.read('war3map.wct')
            manifest = json.loads(archive.read('FF_SOURCE_MANIFEST.json'))
            for entry, fn, field in [('globals.j',lambda s:globals_patch(s,prefix),'globals_sha256'),
                                     ('FF_Runtime.j',lambda s:runtime(s,project),'runtime_sha256')]:
                name = 'source_roundtrip\\'+entry
                original = archive.read(name)
                data = transform(original,fn)
                def record(b):
                    return struct.pack('<I',len(b)+1)+b+b'\0'
                editor = once(editor,record(original),record(data))
                payloads[name] = data
                manifest[field] = digest(data)
            manifest.update(compiled_source_sha256=digest(script),runtime_functions=len(re.findall(rb'(?m)^function ',data)),
                            source_map_sha256=expected,revision=title,engine_playtest=False)
            payloads['war3map.wct'] = editor
            payloads['FF_SOURCE_MANIFEST.json'] = (json.dumps(manifest,indent=2)+'\n').encode()
        elif project == 'ffa':
            editor = archive.read('war3map.wct')
            offset = editor.index(0,4)+1
            size = struct.unpack_from('<I',editor,offset)[0]
            start = offset+4
            original = editor[start:start+size]
            assert original.endswith(b'\0')
            data = transform(original[:-1],patch)+b'\0'
            payloads['war3map.wct'] = editor[:offset]+struct.pack('<I',len(data))+data+editor[start+size:]
        for name, data in payloads.items():
            out = folder/'src'/name
            out.parent.mkdir(parents=True,exist_ok=True)
            out.write_bytes(data)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('project',choices=BASES)
    parser.add_argument('parent',type=Path)
    args = parser.parse_args()
    stage(args.project,args.parent)
