"""Requested common values for regular and alternate troop spawners and the unit panel."""
import re
import struct
from decimal import Decimal

COOLDOWN = {'ugho': 1 / (1.1 * 1.05), 'ogru': 1.2, 'ucry': 1.1, 'hmil': 1.0}
SPEED = {'uban': 1600, 'ngh2': 1700, 'earc': 1750, 'uskm': 1550, 'n04X': 1300}
KODO_HP = {'799x': 700, 'solo': 750, 'ffa': 750}
HP = {'uban': 520, 'ngh2': 650}
TROOP_HP = {'hmil': 950, 'hspt': 700, 'earc': 535}
ATTACK_TIMING = {'earc': .15, 'ugho': .1, 'orai': .2, 'uban': .25, 'h018': .3,
                 'ucry': .15, 'ngh2': .25, 'esen': .2, 'ogru': .2}
WRAITH_RANGE = {'799x':680, 'solo':700, 'ffa':700}
ARMOR = [
    ('SMALL', 'Light', '6969ff'), ('MEDIUM', 'Medium', 'ffff00'),
    ('LARGE', 'Heavy', 'ff5555'), ('FORT', 'Fortified', 'b5b5b5'),
    ('NORMAL', 'Normal', 'eeeeee'), ('HERO', 'Hero', 'bd80ff'),
    ('DIVINE', 'Divine', 'fff8b0'), ('NONE', 'Unarmored', 'ff9696'),
]
ATTACK = {
    'Hero': ('HERO', 'Hero', 'bd80ff'), 'Magic': ('MAGIC', 'Magic', '509bff'),
    'Normal': ('NORMAL', 'Normal', 'ff5555'), 'Pierce': ('PIERCE', 'Piercing', 'dbb8eb'),
    'Siege': ('SIEGE', 'Siege', 'bfff81'), 'Spells': ('SPELLS', 'Spells', '70dddd'),
}
VISIBLE = (1, 2, 3, 5, 7)


def color(label, rgb):
    return '|cff' + rgb + label + '|r'


def combat_text(misc, skin):
    values = dict(re.findall(r'(?m)^DamageBonus(\w+)=([^\r\n]+)', misc))
    matrix = {name: [Decimal(value) for value in values[name].split(',')] for name in ATTACK}
    assert all(len(row) == 8 for row in matrix.values())
    matrix['Normal'][7] = Decimal('1.50')
    replace = ','.join(str(value) for value in matrix['Normal'])
    misc = re.sub(r'(?m)^(DamageBonusNormal=)[^\r\n]+', lambda m: m[1]+replace, misc)
    tips = {}
    for name, (key, label, rgb) in ATTACK.items():
        lines = [color(label, rgb) + ' damage deals']
        for i in VISIBLE:
            _, armor, shade = ARMOR[i]
            lines.append(color(armor, shade) + '  ' + f'{matrix[name][i]:.0%}')
        tips['DAMAGETIP_' + key] = '|n'.join(lines)
    tips['DAMAGETIP_MELEE'] = tips['DAMAGETIP_NORMAL']
    tips['DAMAGETIP_CHAOS'] = color('Chaos', 'ff9955') + ' deals 100% damage to every armor type.'
    assert 'Chaos' not in values or all(Decimal(x) == 1 for x in values['Chaos'].split(','))
    for i, (key, label, shade) in enumerate(ARMOR):
        lines = [color(label, shade) + (' receives' if key == 'NONE' else ' armor receives')]
        lines += [color(attack, rgb) + '  ' + f'{matrix[name][i]:.0%}'
                  for name, (_, attack, rgb) in ATTACK.items()]
        tips['ARMORTIP_' + key] = '|n'.join(lines)
    for key, body in tips.items():
        skin, count = re.subn(r'(?m)^(' + key + r'(?:_V0[CM])?=)[^\r\n]+', lambda m: m[1]+body, skin)
        assert count == 3, (key, count)
    return misc, skin


def spawn_stats(script, project):
    spawn = re.findall(r"set udg_spawn_unit\[(\d+)\]\s*=\s*'(\w{4})'", script)
    for index, uid in spawn:
        edits = {}
        if uid in HP:
            edits.update(HP=HP[uid], armor=0, range=640 if uid=='uban' else WRAITH_RANGE[project])
        if uid == 'n04X':
            edits.update(HP=KODO_HP[project], armor=0)
        if uid in COOLDOWN:
            edits['att_CD'] = format(COOLDOWN[uid], '.9f').rstrip('0').rstrip('.')
        if uid in TROOP_HP:
            edits['HP'] = TROOP_HP[uid]
        if uid == 'hkni':
            edits['range'] = 135
        if uid == 'ugho':
            edits.update(range=120, att_num_dice=2, att_dice_sides=3)
        for key, value in edits.items():
            script, count = re.subn(r'(?m)(set udg_unit_' + key + r'\[' + index + r'\]\s*=\s*)[\d.]+',
                                    lambda m: m[1] + str(value), script)
            assert count == 1, (uid, key, index, count)
    return script


def unit_fields(uid, project):
    edits = {}
    if uid in SPEED:
        edits['ua1z'] = SPEED[uid]
    if uid == 'n04X':
        edits.update(uhpm=KODO_HP[project], udef=0)
    if uid in HP:
        reach = 640 if uid=='uban' else WRAITH_RANGE[project]
        edits.update(uhpm=HP[uid], udef=0, udty='none', uaen=3, uacq=float(reach))
        model = 'BansheeMissile' if uid == 'uban' else 'LichMissile'
        for slot in (1, 2):
            prefix = 'ua' + str(slot)
            target = 'air,ground' if slot == 1 else 'air,ground,structure,ward'
            fields = dict(r=reach, z=SPEED[uid], t='magic' if slot == 1 else 'pierce',
                          w='missile', g=target, m=rf'Abilities\Weapons\{model}\{model}.mdl',
                          c=1.2, b=31 if uid == 'uban' else 39, d=1, s=4 if uid == 'uban' else 3)
            edits.update({prefix+key: v for key,v in fields.items()})
            edits.update({'uma'+str(slot): .10, 'umh'+str(slot): 1,
                          'udp'+str(slot): ATTACK_TIMING[uid], 'ubs'+str(slot): ATTACK_TIMING[uid]})
    if uid in COOLDOWN:
        edits['ua1c'] = COOLDOWN[uid]
        # Ghouls and militia have a separate building weapon.
        if uid in ('ugho', 'hmil'):
            edits['ua2c'] = COOLDOWN['ugho'] if uid == 'ugho' else 1.5 / 1.1
    if uid in TROOP_HP:
        edits['uhpm'] = TROOP_HP[uid]
    if uid == 'ugho':
        edits.update(ua1d=2, ua1s=3, ua2d=2, ua2s=3)
    if uid in ATTACK_TIMING:
        for slot in ('12' if uid in ('ugho', 'uban', 'ngh2') else '1'):
            edits['udp'+slot] = edits['ubs'+slot] = ATTACK_TIMING[uid]
    return edits


def patch_unit(mods, edits, only_existing=False):
    existing = {m[0]: m for m in mods}
    for field, value in edits.items():
        key = field.encode()
        if only_existing and key not in existing:
            continue
        if isinstance(value, str):
            kind, raw = 3, value.encode()+b'\0'
        elif isinstance(value, float):
            kind = existing[key][1] if key in existing and existing[key][1] in (1, 2) else (2 if field.startswith('uma') else 1)
            raw = struct.pack('<f', value)
        else:
            kind, raw = 0, struct.pack('<i', value)
        if key in existing:
            existing[key][1:3] = [kind, raw]
        else:
            mods.append([key, kind, raw, bytes(4)])
