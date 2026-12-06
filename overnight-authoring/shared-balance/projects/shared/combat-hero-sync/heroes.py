"""Merge hero implementation and data while retaining each map's draft and map geometry."""
import re

FN = re.compile(r'(?ms)^[ \t]*function[ \t]+(\w+)[ \t]+takes\b.*?^[ \t]*endfunction\b')
STRINGS_COMMENTS = re.compile(r'"(?:\\.|[^"\\])*"|//[^\n]*')
REFS = re.compile(r'\b(\w+)\s*\(|\bfunction[ \t]+(\w+)')
GLOBAL = re.compile(r'(?m)^[ \t]*(?:constant[ \t]+)?\w+[ \t]+(?:array[ \t]+)?(\w+)[ \t]*(?:=[^\n]*)?$')
PREFIX = ('GD_', 'GTW_', 'GDB_', 'GFB_', 'GFW_', 'GDV_', 'GPS_', 'OM_', 'FS_', 'DK_',
          'MU_', 'MQ_', 'DR_', 'VG_', 'TF_', 'TFP_', 'TF33_', 'TF45_', 'TF46_', 'FF_LearnTip_')
STAT = re.compile(r'(?m)^[ \t]*set udg_hero_(?:STR|AGI|INT|move|turnrate)\w*\[\d+\]\s*=[^\n]+')
INIT = ('GD_Init','GTW_Init','GPS_Init','OM_Init','FS_Init','DK_Init','DR_Init',
        'MU_Init','TFP_Init','VG_Init','FF_CompactHeroTooltips_Init')


def funcs(text):
    return {m[1]: m[0] for m in FN.finditer(text)}


def refs(body):
    code = STRINGS_COMMENTS.sub(' ', body)
    return {a or b for a,b in REFS.findall(code)}


def normalized(body):
    # Retain string literal content, stripping only whitespace between tokens and comments.
    return re.findall(r'"(?:\\.|[^"\\])*"|\w+|[^\s\w]', re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*',
                      lambda m: m[0] if m[0].startswith('"') else '', body))


def hero_scope(donor):
    fn = funcs(donor)
    triggers = re.findall(r'call (InitTrig_\w+)\(\)', fn['FF_Editor_InitTriggers'])
    start = triggers.index('InitTrig_Tentacle_Mass_Root')
    end = triggers.index('InitTrig_HERO_Yeti_Hibernate')
    groups = {n[9:] for n in triggers[start:end+1]}
    group_re = re.compile(r'^(?:InitTrig_|Trig_)(?:'+'|'.join(re.escape(x) for x in groups)+r')(?:_|$)')
    return {n for n in fn if group_re.match(n) or n.startswith(PREFIX) or n in INIT
            or n in ('FF_HeroTooltips_Init', 'FFR9_ApplyAlchemistBounty')}


def global_defs(script):
    block = re.search(r'(?ms)^globals[ \t]*\n(.*?)^endglobals\b',script)[1]
    return {m[1]: m[0] for m in GLOBAL.finditer(block)}


def merge_runtime(donor, target, translate=lambda text:text, editor=False):
    df, tf = funcs(donor), funcs(target)
    candidates = hero_scope(donor)
    if editor:
        # The compact editor runtime uses its own names for preplaced handles.
        donor = re.sub(r'\bgg_(unit|snd)_', r'sf_\1_', donor)
        df = funcs(donor)
    def adapt(body):
        body = translate(body)
        # Map geometry belongs to the recipient. FFA has no detached arena.
        if 'AR_MatchBounds' not in tf:
            body = body.replace('AR_MatchBounds()', 'GetWorldBounds()')
        return body
    # Pull missing dependencies of hero code. Existing non-hero services retain the
    # recipient's implementation, including the local player, economy and mode rules.
    selected = set(candidates)
    queue = list(selected)
    while queue:
        name = queue.pop()
        for dep in refs(adapt(df[name])) & df.keys() - tf.keys() - selected:
            selected.add(dep)
            queue.append(dep)
    replacements = {n:adapt(df[n]) for n in df if n in selected}
    stats = 'Trig_set_hero_stats_Actions'
    donor_stats = '\n'.join(m[0] for m in STAT.finditer(df[stats]))
    assert donor_stats and stats in tf
    # Keep recipient category assignments and deferred hero registrations, which
    # drive its own tavern pages. Apply the donor's ordered stat rows verbatim.
    replacements[stats] = STAT.sub('', tf[stats]).replace('\n','\n'+donor_stats+'\n',1)
    # Solo/FFA draw a different number of offers. Their wildcard slots still need
    # access to every eligible registered hero, including legacy category-zero rows.
    pick = 'SoloFootsTakeTavernHero'
    if pick in tf:
        replacements[pick] = re.sub(
            r'(?m)^                if \( udg_hero_category\[heroIndex\] > 0 and udg_hero_category\[heroIndex\] <= udg_numberofSDcategories \) then\n'
            r'                    (set [^\n]+)\n                    return heroIndex\n                endif',
            r'                \1\n                return heroIndex', tf[pick])
    # Share the exclusions for registered hero types, retaining mode-specific
    # checks (such as Twisted Fate in SD) and non-roster exclusions.
    predicate = 'SoloFootsIsNoMuteHeroType'
    if predicate in tf:
        blocked = set(re.findall(r"'(\w{4})'",df['MF_HeroDisabled']))
        registered = {uid for i,uid in re.findall(r"set udg_hero_type\[(\d+)\]\s*=\s*'(\w{4})'",donor) if int(i)<=94}
        missing = sorted((blocked & registered) - set(re.findall(r"'(\w{4})'",tf[predicate])))
        if missing:
            body = '    if '+' or '.join("heroType == '"+uid+"'" for uid in missing)+' then\n        return true\n    endif\n'
            replacements[predicate] = tf[predicate].replace('\n','\n'+body,1)
    # Register hero handlers that the parent did not start. Preserve its own startup order.
    for name in INIT:
        active = re.search(r'(?:call\s+'+name+r'\s*\(\)|ExecuteFunc\("'+name+r'"\))',target)
        if not active:
            anchor = next(n for n,b in tf.items() if re.search(r'call\s+GD_Init\s*\(\)',b))
            old = replacements.get(anchor, tf[anchor])
            replacements[anchor] = re.sub(r'(call\s+GD_Init\s*\(\))',r'\1\n    call '+name+'()',old,count=1)
    for name in selected:
        if name.startswith('InitTrig_') and not re.search(r'call\s+'+name+r'\(\)',target):
            anchor = next(n for n,b in tf.items() if 'call InitTrig_HERO_Yeti_Hibernate()' in b)
            old = replacements.get(anchor,tf[anchor])
            replacements[anchor] = old.replace('call InitTrig_HERO_Yeti_Hibernate()',
                                                'call '+name+'()\n    call InitTrig_HERO_Yeti_Hibernate()')
    # Remove the retired Guardian detonate trigger from startup if the recipient still registers it.
    for suffix in ('Guardian_Force_Field_Detonate', 'HERO_Mans_best_friend_Chaos_Bark',
                   'HERO_Hook_Throw_Copy', 'HERO_Hook_Loop_Copy', 'HERO_break_loop_if_tp_Copy'):
        retired = 'call InitTrig_' + suffix + '()'
        assert retired not in donor
        for n,b in tf.items():
            if retired in b:
                replacements[n] = replacements.get(n,b).replace(retired,'')
    replacements = {n:b for n,b in replacements.items() if n not in tf or normalized(tf[n])!=normalized(b)}
    dg, tg = global_defs(donor), global_defs(target)
    used = set(re.findall(r'\b\w+\b','\n'.join(adapt(df[n]) for n in selected))) & dg.keys()
    pending = list(used)
    while pending:
        n = pending.pop()
        for dep in set(re.findall(r'\b\w+\b',dg[n])) & dg.keys() - used:
            used.add(dep)
            pending.append(dep)
    target = GLOBAL.sub(lambda m: adapt(dg[m[1]]) if m[1] in used and m[1].startswith(PREFIX)
                        and m[0]==tg.get(m[1]) else m[0], target, count=0)
    add = [adapt(line) for n,line in dg.items() if n in used and n not in tg
           and not (editor and n.startswith('gg_rct_'))]
    target = re.sub(r'(?m)^endglobals\b',lambda m:'\n'.join(add+['endglobals']),target,count=1)
    # Place each new or moved declaration before its first caller. Preserve every
    # untouched body and all comments and declarations outside function bodies.
    bodies = dict(tf)
    bodies.update(replacements)
    deps = {n:refs(b) & bodies.keys() - {n} for n,b in bodies.items()}
    order = {n:i for i,n in enumerate(bodies)}
    emitted, visiting = set(),set()
    def emit(n):
        if n in emitted:
            return ''
        if n in visiting:
            raise ValueError('Cyclic JASS dependency: '+n)
        visiting.add(n)
        parts = [emit(dep) for dep in sorted(deps[n],key=order.get) if dep not in emitted]
        visiting.remove(n)
        emitted.add(n)
        return '\n\n'.join(x for x in parts+[bodies[n]] if x)
    result = FN.sub(lambda m:emit(m[1]), target)
    result += '\n\n'+'\n\n'.join(emit(n) for n in bodies if n not in emitted)+'\n'
    return result, selected, sorted(replacements)
