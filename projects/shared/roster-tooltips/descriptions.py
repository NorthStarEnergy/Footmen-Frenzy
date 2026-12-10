"""Render pick, learn and cast text from effective map fields and JASS.

No setters for game data. Numeric placeholders name WC3 fields, optionally
prefixed by a helper ability. A leading % converts a factor to a percentage.
"""
import re
from difflib import get_close_matches

def fmt(x):
    if not isinstance(x,(int,float)):
        return str(x)
    return ('%.4f'%x).rstrip('0').rstrip('.')

def plain(s):
    return re.sub(r'\|c[0-9a-fA-F]{8}|\|r','',str(s)).replace('|n',' ')

def abilities(d,u):
    basic=[a for a in d.kit(u) if d.val(a,'arlv')!=6]
    ult,=[a for a in d.kit(u) if d.val(a,'arlv')==6]
    assert len(basic)==3 and d.val(ult,'alev')==3
    return basic,ult

def pick(d,u,stats):
    before=' '.join(plain(d.val(u,'utub')).split())
    basic,ult=abilities(d,u)
    title=plain(d.val(u,'unam')).strip('"')
    names=[d.name(a) for a in basic]
    rank=re.search(r'Skill level\s*:\s*(Easy|Medium|Hard|Very Hard)',before,re.I)
    role=re.search(r'Category\s*:\s*(.*?)(?: Pro Tip| 1st skill| Attacks|$)',before,re.I)
    rows=['|cffffcc00'+title+'|r'+('  •  '+role[1] if role else '')+('  •  '+rank[1].title() if rank else ''),
          '  •  '.join(names),'|cffffcc00Ultimate|r  '+d.name(ult)]
    primary=str(d.val(u,'upra')).upper()
    assert primary in ['STR','AGI','INT']
    rows+=['','|cffffcc00Normal start and growth per level|r']
    for f in ('STR','AGI','INT'):
        rows.append(f+'  '+fmt(stats[f+'_base'])+'  +'+fmt(stats[f+'_inc'])+('  (primary)' if f==primary else ''))
    mask=d.val(u,'uaen')
    targets={v for w in (1,2) if mask & w for v in str(d.val(u,'ua%dg'%w)).split(',')}
    assert 'ground' in targets
    rows+=['','Attacks ground'+(' and air' if 'air' in targets else '')+' units.']
    # Preserve a suggested opener only when it maps to a real basic skill.
    rec=re.search(r'1st skill\s*:\s*(.*?)(?= Attacks |$)',before,re.I)
    if rec:
        norm=lambda s:re.sub('[^a-z]','',s.lower())
        options={norm(s):s for s in names}
        match=get_close_matches(norm(rec[1]),options,1,.87)
        if match: rows.append('Suggested first skill  •  '+options[match[0]])
    return '|n'.join(rows)

def blocks(d,a):
    p=d.parent.get(a,a)
    # Template mode renders both the rank's numbers and the learn progression.
    duration=' Lasts {adur}s on units and {ahdu}s on heroes.'
    stun=' Stuns units for {adur}s and heroes for {ahdu}s.'
    radius=' Radius {aare}.'
    shared={
      'AHhb':'Heal a friendly living unit for {Hhb1} HP or deal half that damage to an undead enemy.',
      'AEsh':'Poison an enemy for {Esh5} impact damage and {Esh1} every {acas}s. The initial {%Esh2}% movement slow fades over time.'+duration,
      'AEsf':'Channel for up to {adur}s. Enemies within {aare} take {Esf1} damage every {Esf2}s. Buildings take {%Esf3}% of that damage.',
      'AEbl':'Blink between {Ebl2} and {Ebl1} distance toward the target point.',
      'ANdh':'In a {aare} radius, enemies move {%Nsi3}% slower and have a {%Nsi2}% chance to miss. Breath of Fire can ignite them.'+duration,
      'ANfa':'Each frost arrow adds {Hca1} damage and slows movement by {%Hca2}% and attacks by {%Hca3}%.'+duration,
      'ANdb':'Attacks have a {Ocr1}% critical chance for +{Ocr3} damage and a ×{Ocr2} multiplier. Evades {%Ocr4}% of incoming attacks.',
      'AEmb':'Burn up to {Emb1} mana from an enemy. Deal spell damage equal to the mana removed.',
      'AUts':'Gain {Uts3} armor and return {%Uts1}% of melee attack damage to the attacker.',
      'Ablo':'Boost an ally’s attack speed by {%Blo1}% and movement speed by {%Blo2}%.'+duration,
      'AOre':'Revive {Ore1}s after death when the ability is ready.',
      'AHab':'Friendly units within {aare} regenerate {Hab1} additional mana per second.',
      'AEar':'Allied ranged units within {aare} gain {%Ear1}% bonus attack damage.',
      'AEah':'Allies within {aare} return {%Eah1}% of melee attack damage.',
      'ACac':'Allies within {aare} gain {%Cac1}% attack damage.',
      'AUau':'Allies within {aare} gain {%Uau1}% movement speed and regenerate {Uau2} additional HP per second.',
      'AUav':'Allied melee units within {aare} recover {%Uav1}% of their attack damage as life.',
      'AOae':'Allies within {aare} gain {%Oae1}% movement speed and {%Oae2}% attack speed.',
      'AHad':'Allies within {aare} gain {Had1} armor.',
      'AHtc':'Deal {Htc1} damage to ground enemies within {aare}. Slow movement by {%Htc3}% and attacks by {%Htc4}%.'+duration,
      'AOhx':'Turn an enemy into a critter, disabling its attacks and spells.'+duration,
      'AHbn':'Turn the target ethereal. It cannot attack and is immune to physical attacks. Magic damage and healing are amplified.'+duration,
      'AHbh':'Attacks have a {Hbh1}% chance to deal {Hbh3} bonus damage and stun the target for {adur}s ({ahdu}s on heroes).',
      'AHav':'Gain {Hav1} armor, {Hav2} HP, {Hav3} attack damage and spell immunity for {adur}s.',
      'AOcr':'Attacks have a {Ocr1}% chance to deal ×{Ocr2} damage.',
      'AEev':'Evade {%Eev1}% of incoming attacks.',
      'ANfl':'Strike up to {Ocl2} eligible enemies in a cone for {Ocl1} damage each.',
      'AOhw':'Heal the first target for {Ocl1} HP. The wave reaches up to {Ocl2} allies, healing {%Ocl3}% less at each bounce.',
      'Aens':'Bind an enemy in place. Air units can be attacked as ground units.'+duration,
      'AEer':'Prevent an enemy from moving or attacking and deal {Eer1} damage per second.'+duration,
      'Afae':'Reveal an enemy and reduce its armor by {Fae1}.'+duration,
      'Amls':'Channel to stun an enemy and deal {mls1} damage per second.'+duration,
      'AUim':'Impale ground enemies in a line for {Uim3} damage.'+stun,
      'ANst':'Channel for up to {adur}s. Each impact deals {Nst3} damage within {Nst4}. The target area has radius {aare}.',
      'ANab':'Reduce armor by {Nab3}. Every {Nab6}s the main target takes {Nab4} damage and nearby enemies take {Nab5}. Movement modifier {%Nab1}%, attack speed modifier {%Nab2}%.'+duration+radius,
      'ANic':'Each successive hit on the same target adds {Nic1} damage. If the target dies while marked, the explosion deals {Nic2} within {Nic3} and {Nic4} in the outer ring out to {Nic5}.'+duration,
      'AEim':'While active, deal {Eim1} damage every {adur}s within {aare}. Drains {Eim2} mana per second. Toggle off to stop.',
      'AUdp':'Sacrifice an eligible friendly unit. Recover {%Udp2}% of its life as HP and {%Udp1}% as mana.',
      'AUdr':'Sacrifice an eligible friendly unit. Recover {%Udp1}% of its life as mana and {%Udp2}% as HP.',
      'AUfn':'Deal {Ufn2} to the primary target plus {Ufn1} area damage in radius {aare}. Slows movement and attack speed.'+duration,
      'ANsi':'Silence enemies within {aare}. Rank 6 also disables melee and ranged attacks.'+duration,
      'ANvc':'Channel a volcano with {Nvc2} waves of {Nvc1} projectiles. Each hit deals {Nvc5} damage. Buildings take {%Nvc6}% damage.'+stun+radius,
      'AOeq':'Channel an earthquake that damages buildings for {Oeq2} per second and slows units by {%Oeq3}%. Duration {adur}s.'+radius if a=='AOeq' else None,
    }
    if a in ('A03K','A07R'):return 'Enemies within {aare} lose {-%Oae1}% movement speed and {-%Oae2}% attack speed.'
    if a=='A041':return 'Dispel effects on the caster and create {Omi1} mirror images for {adur}s. Each deals {%Omi2}% of normal attack damage and takes ×{Omi3} damage.'
    if a=='A0NB':return 'After 1.3s, enemies within 300 take {wrath} damage each, doubled against a lone target. The accompanying impact deals {A0LT.Wrs1} damage and stuns for {A0LT.adur}s.'
    if a=='A0NF':return 'Web enemies within {aare} for {A0NI.adur}s ({A0NI.ahdu}s on heroes). Summon {A0MQ.Hwe2} spiderlings for {A0MQ.adur}s.'
    if a=='A0M1':return 'Send an ally home and restore {A0EK.Rej1} life and {A0EK.Rej2} mana over {A0EK.adur}s. Against an enemy, silence it, cut attack damage by {%ANso.Nso3}% and deal {ANso.Nso1} every {ANso.Nso2}s for {ANso.adur}s ({ANso.ahdu}s on heroes).'
    if a=='AHdr':return 'Channel on an enemy to steal {Ndr2} mana and {Ndr1} life every {Ndr3}s. On an ally, give {Ndr5} mana and {Ndr4} life per second.'+duration
    if a=='AHre':return 'Revive up to {Hre1} eligible friendly units from corpses within {aare}.'
    if a=='AOww':return 'Spin for {ahdu}s, gaining spell immunity and dealing {Oww1} damage per second to ground enemies within {aare}.'
    if a=='ANcs':return 'Fire {Ncs3} rockets within {aare} over {Ncs6}s, dealing {Ncs1} damage per rocket up to {Ncs4} total. Buildings take {%Ncs5}% damage.'+stun
    if a=='AHCR':return 'Leap to the target area. On landing, knock enemies into the air and deal {#HCr_Setup_Damage} damage within {aare}.'
    if a=='AHAM':return 'Reset Hammer and Shock. For 25s the next Hammer gains {#HU_Damage_Per_Lvl} bonus damage.'
    if a=='A0R7':return 'Throw the staff up to 950. On contact with an eligible ally, teleport there and heal eligible allies within 425 for {#Jungle_Heal} HP.'
    if a=='A0LO':return 'Throw the staff up to 900. On contact, teleport to the target and deal {A0RF.Wrs1} damage within {A0RF.aare}. Stun for {A0RF.adur}s.'
    if a=='A0EE':return 'Smite enemies in a line for {Osh1} damage, up to {Osh2} total. Heal eligible allies in the path for {A0EF.Hea1} HP.'
    if a in ('A0GU','A0L3'):return 'Pull the first eligible unit hit back toward the caster. Reach {aran}. The impact spell deals {A0GX.Htb1} damage and stuns units for {A0GX.adur}s or heroes for {A0GX.ahdu}s.'
    if a=='A006':return 'Knock the target back {knock}. The smash deals {smash} damage to an enemy or heals an ally for {smash_heal}. The native hit has {Ocl1} damage.'
    if a in ('A08G','A0ST'):return 'Charge up to 780. Enemies within 185 take {charge} charge damage once per cast. Each stomp pulse deals {ATRS.Wrs1} damage and stuns for {ATRS.adur}s.'
    if a=='A0Q4':return 'Launch a wave up to 1300. On impact, deal {#QS_Damage_Copy} within 175 and cripple enemies for {S007.adur}s ({S007.ahdu}s on heroes).'
    if a=='A0OE':return 'Fire a bullet up to 1350. At impact, deal {#QS_Damage} damage within 110. The stun deals {A0OF.Htb1} additional damage and lasts {A0OF.adur}s ({A0OF.ahdu}s on heroes).'
    if a in ('A0NN','ATOR'):return 'Send a wave up to {#SW_Distance}. Knock up enemies and deal {#SW_Damage} damage. The stun lasts {AJTD.adur}s and deals {AJTD.Htb1} additional damage.'
    if a in ('ANSP','A0L0'):
        weapon,table,st,dist,area=('hammer','NS_Damage','AHAS',1150,110) if a=='ANSP' else ('axe','NS_Damage_Copy','A0UF',1100,180)
        return ('Throw a '+weapon+' for {#'+table+'} base damage within '+str(area)+'. Travel adds up to 100% at '+str(dist)+'. The stun deals {ST.Htb1} additional damage and lasts {ST.adur}s ({ST.ahdu}s on heroes).').replace('ST.',st+'.')
    if a in ('A0QD','A0QF'):
        table,aux=('Zeus_Shock_Damage','A0Q6') if a=='A0QD' else ('WooJ_Shock_Damage','A0JX')
        return ('Purge the target. Against enemies, deal {#'+table+'} damage plus {S.Prg3} to summons. Immobilize units for {S.Prg4}s or heroes for {S.Prg5}s. The slow lasts {S.adur}s ({S.ahdu}s on heroes).').replace('{S.','{'+aux+'.')
    if a in ('A0G7','A0I7'):return 'Add {A0FF.Idic} attack damage. Hits reduce armor by {A0FF.Iarp} for {A0FF.adur}s on units and {A0FF.ahdu}s on heroes.'
    if a=='A0CC':return 'Create six flame strikes around the caster. Each has radius {A0CD.aare}. The initial flames deal {A0CD.Hfs1} every {A0CD.Hfs2}s and the lingering flames deal {A0CD.Hfs3} every {A0CD.Hfs4}s.'
    if a=='AUan':return 'Raise up to {Uan1} corpses within {aare} to fight for {adur}s.'
    if a=='AEtq':return 'Channel for up to {adur}s to heal allies within {aare} for {Etq1} HP every {Etq2}s.'
    if a=='ANba':return 'Add {Nba1} attack damage. If an eligible target dies within {adur}s, raise {Nba2} minions for {Nba3}s.'
    if a=='AHmt':return 'Teleport up to {Hmt1} friendly units within {aare}, including the caster, to a friendly ground unit or structure. Delay {Hmt2}s.'
    if a=='A0H8':return 'Make an ally invisible until it attacks or uses an ability.'+duration
    if a=='S003':return 'Slow movement by {%Cri1}%, reduce attack speed by {%Cri2}% and reduce attack damage by {%Cri3}%.'+duration
    if a in ('AOsh','A0AQ'):return 'Deal {Osh1} damage to enemies in a line, up to {Osh2} total. Travels {Osh3}.'
    if a=='AEfk':return 'Deal {Efk1} damage to nearby eligible enemies within {aare}, up to {Efk2} total damage.'
    if a=='AHfs':return 'Ignite a {aare} radius. The initial flames deal {Hfs1} every {Hfs2}s and the lingering flames deal {Hfs3} every {Hfs4}s.'
    if a=='ANso':return 'Silence the target, reduce its attack damage by {%Nso3}% and deal {Nso1} damage every {Nso2}s.'+duration
    if a=='A03J':return 'Enemies within {aare} lose {-%Cac1}% attack damage.'
    if a=='A012':return 'Enemies within {aare} lose {-Had1} armor.'
    if a=='A00F':return 'Sacrifice an eligible friendly unit. Recover {%Udp2}% of its life as HP.'
    if a=='A0JK':return shared[p]+' Does not stack with Unholy Aura.'
    if a in ('A0KN','A05X','AUcs'):return 'Deal {Ucs1} damage per enemy in a cone, up to {Ucs2} total damage. Travels {Ucs3}.'
    if a in ('A003','AOws','A04A'):return 'Deal {Wrs1} damage to ground enemies within {aare}.'+stun
    if p in ('AHtb','ANfb'):return 'Hit one enemy for {Htb1} damage.'+stun+(' Knocks the target back.' if a=='A0ED' else '')
    if a in ('ANht','Agh4'):return 'Reduce the attack damage of enemies within {aare} by {%Roa1}% and their armor by {Roa2}.'+duration
    if a=='AOcl':return 'Strike up to {Ocl2} enemies. The first hit deals {Ocl1} damage. Each bounce loses {%Ocl3}% damage and can reach {aare}.'
    if a in ('A0BI','Ar5u','A0U6','AHbz','ANrf'):
        text='Channel {Hbz1} waves within {aare} of the target point. Each wave deals {Hbz2} damage. Wave interval {acas}s.'
        if d.val(a,'Hbz5',1):text+=' The lingering effect deals {Hbz5} damage per second for {adur}s.'
        return text
    if a=='A051':return 'Bombard a {aare} radius with {Ncs3} fire pillars. Each deals {Ncs1} damage, up to {Ncs4} total damage.'+stun
    if a=='A0LB':return 'Web holds a unit for {adur}s or a hero for {ahdu}s. Faerie Fire reveals the target and reduces its armor by {A0TP.Fae1} for {A0TP.adur}s.'
    if a=='A04S':return 'Hex eligible enemies within {hex_radius}. They cannot attack or cast spells for {A04H.adur}s ({A04H.ahdu}s on heroes).'
    if a=='A06T':return 'Send a ship to explode at the target point, dealing {A05Q.Wrs1} damage within {A05Q.aare}. Stuns units for {A05Q.adur}s and heroes for {A05Q.ahdu}s.'
    if a in ('A03B','A0B1'):
        helper='A02A' if a=='A03B' else 'A06P'
        return ('Root eligible enemies within {Oeq4}. They cannot move or attack and take {ROOT.Eer1} damage per second for {ROOT.adur}s ({ROOT.ahdu}s on heroes).').replace('ROOT',helper)
    if a=='A0G8':return ('After 0.6s, enemies within 165 take {defile} damage each, doubled against a lone target. Within {A0FZ.aare}, the additional blast deals {A0FZ.Htc1}, slows movement by {%A0FZ.Htc3}% and slows attacks by {%A0FZ.Htc4}% for {A0FZ.adur}s.')
    if a=='A0G5':return 'Curse enemies within {curse_radius} for {A0G1.adur}s. Miss chance {%curse}%. The accompanying howl reduces armor by {A0G2.Roa2} and attack damage by {%A0G2.Roa1}%.'
    if a=='ACRA':return 'Gain {Had1} armor. Attacks have a 20% chance to trigger retaliation for {melee} damage against melee attackers or {ranged} against ranged attackers within 400 range. The stun deals {ACRE.Htb1} extra damage and lasts {ACRE.adur}s.'
    if a=='AINC':return 'Swap places with the target. Enemies move {%A0A6.Slo1}% slower and attack {%A0A6.Slo2}% slower for {A0A6.adur}s ({A0A6.ahdu}s on heroes).'
    if a in ('ANto','A0LN'):return 'Channel a controllable tornado for up to {adur}s. It tosses ground enemies, slows movement by {-%Aasl.Slo1}% and burns enemies within {burn_radius} for {burn} damage per second. It also damages nearby buildings.'
    if a=='A0JO':return 'Dash up to 806 in the chosen direction. Obstacles can shorten the dash.'
    if a=='A0B6':return 'Place a stationary healing ward for {adur}s. It has {wardhp} HP and heals nearby organic allies for {%Aoar.Oar1}% of maximum HP per second within {Aoar.aare}.'
    if a=='A0OH':return 'Open a portal for {adur}s. It produces a troll every {Nsy1}s. Each troll lasts {Nsy3}s.'
    if a=='ANdo':return 'Doom an eligible non-hero enemy. It cannot cast spells and takes {Ndo1} damage per second. Doom cannot be dispelled. Its death summons {Ndo2} demons for {Ndo3}s.'
    if a=='ANlm':return 'Summon {Hwe2} Lava Spawn for {adur}s. A spawn can split after {Nlm3} attacks. Generation limit {Nlm6}.'
    if a=='A09D':return 'Summon one fire dragon and one frost dragon for {dragonlife}s.'
    if p=='AUin':return 'Summon a '+('Marauder' if a=='A0DK' else 'fiery Infernal')+' for {Uin2}s. The impact deals {Uin1} damage within {aare}.'+stun
    if p=='AUls':return 'Release {Uls1} '+('crows' if a=='A0KT' else 'locusts')+' for {adur}s. Up to {Uls3} may attack a single target. Each returns health equal to {%Uls4}% of the damage it deals.'+radius
    if a in ('ANs1','ANs2'):
        noun,spawn=('factory','Clockwerk Goblin') if a=='ANs1' else ('treasury','Moneybag')
        return 'Create a '+noun+' for {adur}s. It produces a '+spawn+' every {Nsy1}s. Each lasts {Nsy3}s and explodes for {explosion} damage on death.'
    return shared.get(p)

def array(d,key,n):
    if not hasattr(d,'rank_arrays'):d.rank_arrays={}
    scope={'Wrath_Damage':'Trig_HERO_Shattering_Strike_Action_Actions','HCr_Setup_Damage':'Trig_Holy_Crash_Setup_Actions',
           'SW_Damage':'Trig_Medivh_Gust_Cast_Actions','SW_Distance':'Trig_Medivh_Gust_Cast_Actions'}
    if key not in d.rank_arrays:
        src=d.j if key not in scope else d.j.split('function '+scope[key]+' takes')[1].split('endfunction')[0]
        d.rank_arrays[key]=re.findall(r"set udg_"+key+r"\[(\d+)\]\s*=\s*('....'|[\d.]+)",src)
    v,={val for idx,val in d.rank_arrays[key] if int(idx)==n}
    return v[1:-1] if v[0]=="'" else float(v)

def value(d,a,n,f):
    if f.startswith('-'):return -value(d,a,n,f[1:])
    if f.startswith('%'):return value(d,a,n,f[1:])*100
    if f.startswith('#'):return array(d,f[1:],n)
    if f=='smash':return 60+75*n
    if f=='smash_heal':return 200+100*n
    if f=='knock':return 320+50*n
    if f=='charge':return 50+55*n if a=='A0ST' else 40+45*n
    if f=='defile':return array(d,'Defile_Damage',n)
    if f=='wrath':return array(d,'Wrath_Damage',n)
    if f=='dragonlife':return array(d,'Summon_Dragons_Duration',n)
    if f=='wardhp':return d.val(d.val(a,'hwdu',n),'uhpm')
    if f=='hex_radius':return 150+25*n
    if f=='curse_radius':return 235+15*n
    if f=='curse':return d.obj['A0G1']['Crs\x00',n]
    if f=='melee':return 30*n
    if f=='ranged':return 15*n
    if f=='explosion':
        spell=d.val(d.val(a,'Nsy2',n),'uabi')
        return d.val(spell,'Dda2',1)
    if f.startswith('burn'):
        spell=d.val(d.val(a,'Ntou',n),'uabi').split(',')[0]
        return d.val(spell,'aare' if f=='burn_radius' else 'Eim1',1)
    if '.' in f:
        a,f=f.split('.')
        n=min(n,d.val(a,'alev') or 1)
    val=d.val(a,f,n)
    if val in (None,' - ','_') and f in ('amcs','aran','acdn','Udp2','Udp1'):return 0
    if not isinstance(val,(float,int)):raise ValueError((a,f,n,val))
    return val

def unit(d,u,brief=False):
    v=lambda f:d.val(u,f)
    parts=[fmt(v('uhpm'))+' HP',fmt(v('udef'))+' armor']
    if v('uaen') & 1:
        lo=v('ua1b')+v('ua1d')
        hi=v('ua1b')+v('ua1d')*v('ua1s')
        parts+=[f"{lo}–{hi} {v('ua1t')} damage every {fmt(v('ua1c'))}s at range {fmt(v('ua1r'))}"]
    else:parts.append('no basic attack')
    skills=[d.name(a) for a in str(v('uabi') or '').split(',') if a and a not in ('Aloc','ARal','AInv')]
    name=plain(v('unam')).strip('"')
    return name+'  •  '+', '.join(parts).replace('spells damage','spell damage')+'.'+(' '+', '.join(skills).rstrip('!')+'.' if skills and not brief else '')

def extra(d,a,n):
    p=d.parent.get(a,a)
    f={'ANdo':'Ndou','ANlm':'Hwe1','AUin':'Uin4','AUls':'Ulsu','ANba':'Nbau'}.get(p)
    if f:return [unit(d,d.val(a,f,n))]
    if a=='A0NF':return [unit(d,d.val('A0MQ','Hwe1',n))]
    if a=='A09D':return [unit(d,array(d,'Summon_Dragons_Type_'+str(i),n)) for i in (1,2)]
    if a in ('ANs1','ANs2','A0OH'):
        return [unit(d,d.val(a,'Nsyu',n)), unit(d,d.val(a,'Nsy2',n))]
    return []

def render(d,a):
    tpl=blocks(d,a)
    if not tpl:return None
    ranks=range(1,int(d.val(a,'alev'))+1)
    costs=[]
    for f,label in [('amcs','Mana'),('acdn','Cooldown (s)'),('aran','Cast range')]:
        if f=='aran' and (d.parent.get(a,a) in ('AEbl','AOcr','ANdb','AHad') or a in ('A0JO','A0GU','A0L3')
                          or max(value(d,a,n,f) for n in ranks)>=99999):continue
        if any(value(d,a,n,f)>0 for n in ranks):costs.append(label+' {'+f+'}')
    def fill(t,ns):
        def replace(m):
            arr=[fmt(value(d,a,n,m[1])) for n in ns]
            return arr[0] if len(set(arr))==1 else '/'.join(arr)
        return re.sub(r'\{([^}]+)\}',replace,t)
    learn='|n'.join([fill(tpl,ranks)]+[fill(s,ranks) for s in costs])
    cast=[]
    for n in ranks:
        lines=[fill(tpl,[n])]+extra(d,a,n)
        if d.parent.get(a,a)=='ANsi' and n!=6:
            lines[0]=lines[0].replace(' Rank 6 also disables melee and ranged attacks.','')
        if costs:lines.append('  •  '.join(fill(s,[n]) for s in costs))
        cast.append('|n'.join(lines))
    # Distinguish ranks where the spell is constant but the summoned unit changes.
    units=[extra(d,a,n) for n in ranks]
    for idx in range(len(units[0])):
        parts=[s[idx].split('  •  ',1)[1].split(', ',2) for s in units]
        group='Summon' if len(units[0])==1 else (
            ('Fire dragon','Frost dragon') if a=='A09D' else ('Structure','Spawn'))[idx]
        for j,metric in enumerate(('HP','armor','attack')):
            vals=[s[j].split(' ')[0] for s in parts]
            if j==2:vals=['0' if v=='no' else v for v in vals]
            if len(set(vals))>1:learn+='|n'+group+' '+metric+'  '+' / '.join(vals)
    return learn,cast
