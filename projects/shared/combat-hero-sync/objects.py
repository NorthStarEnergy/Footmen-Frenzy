"""Resolve cross-map string references and copy the hero objects and imported art they use."""
import re
import struct
from collections import defaultdict
from copy import deepcopy
from pathlib import Path, PureWindowsPath

from restore_rc6_item_text import parse, dump, strings
from combat import HP, SPEED, COOLDOWN, patch_unit, unit_fields
from heroes import funcs, global_defs

TABLES = ('war3map.w3u','war3mapSkin.w3u','war3map.w3a','war3mapSkin.w3a',
          'war3map.w3h','war3mapSkin.w3h')
# Hiring requirements, stock and slot layouts are map-mode data.
HIRING = set(b'ubpx ubpy uhot ureq urqa usma usrg usst'.split()) | {f'urq{i}'.encode() for i in range(1,10)}
TRIGSTR = re.compile(rb'\bTRIGSTR_(\d+)\b')


def object_id(header):
    return (header[:4] if header[4:8] == bytes(4) else header[4:8]).decode('ascii')


def parts(name, mod):
    skip = 8 if name.endswith('.w3a') else 0
    return mod[2][:skip], mod[2][skip:]


class StringMap:
    def __init__(self, donor, target):
        self.original = target
        self.source = strings(donor)
        self.dest = strings(target)
        self.by_value = {v:k for k,v in self.dest.items()}
        self.added = {}
        self.next_id = max(self.dest)+1

    def translate(self, data):
        def override(m):
            key = int(m[1])
            value = self.source[key]
            if self.dest.get(key) == value:
                return m[0]
            if value not in self.by_value:
                self.by_value[value] = self.next_id
                self.added[self.next_id] = value
                self.next_id += 1
            return b'TRIGSTR_' + str(self.by_value[value]).encode()
        return TRIGSTR.sub(override,data)

    def finish(self):
        nl = b'\r\n' if b'\r\n' in self.original else b'\n'
        return self.original + b''.join(nl.join([b'',b'STRING '+str(k).encode(),b'{',
                         v.replace(b'\r\n',b'\n').replace(b'\n',nl),b'}',b'']) for k,v in self.added.items())


class Tables:
    def __init__(self, archive):
        self.data, self.entries, self.by_id = {}, {}, defaultdict(list)
        for name in TABLES:
            raw = archive.read(name)
            obj = parse(raw, name.endswith('.w3a'))
            assert dump(obj) == raw
            self.data[name] = obj
            self.entries[name] = {}
            for index, table in enumerate(obj[1]):
                for entry in table:
                    uid = object_id(entry[0])
                    self.entries[name][uid] = index,entry
                    self.by_id[uid].append((name,entry))

    def combat(self, project):
        for uid in set(HP)|set(SPEED)|set(COOLDOWN):
            edits = unit_fields(uid, project)
            patch_unit(self.entries['war3map.w3u'][uid][1][1],edits)
            if uid in self.entries['war3mapSkin.w3u']:
                patch_unit(self.entries['war3mapSkin.w3u'][uid][1][1],edits,only_existing=True)


def dependency_ids(donor, script, selected):
    fn = funcs(script)
    roster = {v for i,v in re.findall(r"set udg_hero_type\[(\d+)\]\s*=\s*'(\w{4})'", script) if int(i)<=94}
    roster.update(('HDk1','HVg1','HMu1'))
    assert len(roster) == 97 and 'H043' in roster
    spells = '\n'.join(fn[n] for n in selected)
    defs = global_defs(script)
    spells += '\n'+'\n'.join(defs[name] for name in set(re.findall(r'\b\w+\b',spells)) & defs.keys())
    troop_ids = set(re.findall(r"set udg_(?:spawn_unit|base_type)\[\d+\]\s*=\s*'(....)'",script))
    selected_ids = set()
    queue = list(roster | set(re.findall(r"'([A-Za-z0-9]{4})'",spells)))
    while queue:
        uid = queue.pop()
        if uid in selected_ids or uid not in donor.by_id or uid in troop_ids:
            continue
        selected_ids.add(uid)
        for name,(header,mods) in donor.by_id[uid]:
            if name.endswith('.w3u') and uid in roster and header[0:1].isupper():
                queue.append(header[:4].decode())
            for mod in mods:
                if mod[1] != 3:
                    continue
                field = mod[0]
                if name.endswith('.w3u') and field not in (b'uabi',b'uhab',b'udaa'):
                    continue
                if name.endswith('.w3a') and not (field in (b'abuf',b'aeff',b'ata0') or field[0:1].isupper()):
                    continue
                _, v = parts(name,mod)
                for ref in v[:-1].split(b','):
                    if re.fullmatch(rb'[A-Za-z0-9]{4}',ref):
                        queue.append(ref.decode())
    return selected_ids, spells, roster


def merge_tables(donor, target, ids, wts):
    assets = set()
    for name in TABLES:
        for uid in sorted(ids):
            old = target.entries[name].get(uid)
            new = donor.entries[name].get(uid)
            keep = HIRING if name.endswith('w3u') and uid[0].isupper() else set()
            if not new and not old:
                continue
            old_mods = old[1][1] if old else []
            kept = [m for m in old_mods if m[0] in keep]
            if not new:
                if kept:
                    old[1][1] = kept
                else:
                    target.data[name][1][old[0]].remove(old[1])
                continue
            index, (header,mods) = new
            new_mods = []
            for mod in mods:
                if mod[0] in keep:
                    continue
                mod = deepcopy(mod)
                if mod[1] == 3:
                    prefix, v = parts(name,mod)
                    mod[2] = prefix + wts.translate(v)
                    if not prefix or name.endswith('w3a'):
                        assets.update(x.strip() for x in v[:-1].decode().split(',') if
                                      re.fullmatch(r'[^|\r\n<>]{1,240}\.(?:mdl|mdx|blp|dds|tga|wav|mp3)',x.strip(),re.I))
                new_mods.append(mod)
            if old and old[0] == index:
                old[1][:] = [header, new_mods + kept]
            else:
                if old:
                    target.data[name][1][old[0]].remove(old[1])
                target.data[name][1][index].append([header,new_mods+kept])
    return assets


def asset_payloads(donor, target, paths):
    imported = target.read('war3map.imp')
    version,count = struct.unpack_from('<II',imported)
    listed = {v[1:].decode().lower() for v in imported[8:].split(b'\0') if v}
    out, seen, added = {},set(),[]
    queue = list(paths)
    while queue:
        path = queue.pop().strip().replace('\\\\','\\').replace('/','\\')
        if path.lower().endswith('.mdl'):
            path = path[:-4]+'.mdx'
        if path.lower() in seen or not path:
            continue
        seen.add(path.lower())
        # Warcraft resolves standard game assets when the archive has no override.
        try:
            raw = donor.read(path)
        except KeyError:
            continue
        try:
            old = target.read(path)
        except KeyError:
            old = None
        if raw != old:
            out[path] = raw
        if path.lower() not in listed:
            added.append(path)
            listed.add(path.lower())
        if raw.startswith(b'MDLX'):
            pos = 4
            while pos+8<=len(raw):
                size = struct.unpack_from('<I',raw,pos+4)[0]
                if raw[pos:pos+4]==b'TEXS':
                    for start in range(pos+8,pos+8+size,268):
                        queue.append(raw[start+4:start+264].split(b'\0')[0].decode('latin1'))
                pos += 8+size
        if '\\commandbuttons\\' in path.lower():
            icon = PureWindowsPath(path)
            queue.append(str(icon.parent.parent / 'CommandButtonsDisabled' / ('DIS'+icon.name)))
        if path.lower().endswith('.mdx') and not path.lower().endswith('_portrait.mdx'):
            queue.append(path[:-4]+'_Portrait.mdx')
    if added:
        out['war3map.imp'] = struct.pack('<II',version,count+len(added))+imported[8:] + b''.join(
            b'\r'+path.encode()+b'\0' for path in sorted(added))
    return out
