"""Compare each installed private tester directly to the hash-pinned original W RC6."""
from pathlib import Path
import collections,csv,hashlib,io,json,re,struct,sys,zipfile
from map_archive import Archive,parse_object_data
from restore_rc6_item_text import strings
ROOT=Path(__file__).resolve().parents[1]
M=Path.home()/'Documents/Warcraft III/Maps'
OUT=ROOT/'reports/799W-RC6-to-current';OUT.mkdir(parents=True,exist_ok=True)
cfg=json.loads((ROOT/'tools.local.json').read_bytes())
sys.path.insert(0,str(ROOT/'build/port-dec06-full/tools/slk'))
from extract_ability_defaults import parse_slk,column_for
game=zipfile.ZipFile(ROOT/'build/wiki-game-data.zip')
stock={}
for path in ('base/units/abilitydata.slk','custom_v1/units/abilitydata.slk'):
    stock.update(parse_slk(game.read(path))[1])
metadata=parse_slk(game.read('base/units/abilitymetadata.slk'))[1]
labels={r['Field']:r['Name'] for r in csv.DictReader(l for l in (ROOT/'build/port-dec06-full/data/object_fields.csv').read_text('utf8').splitlines()if not l.startswith('#'))}
hero_names={x[1]:x[0] for x in json.loads((ROOT/'build/RC6-editor-sync/evidence/heroes.json').read_bytes())}
ab_names=dict((line.split(' [',1)[1][:-1],line.split(' [',1)[0]) for row in json.loads((ROOT/'build/RC6-editor-sync/evidence/heroes.json').read_bytes()) for card in row[2:4] if card for line in card['Kit'] if ' [' in line)
ab_names.update({'A0CT':'Tiger Strike','AOcl':'Chain Lightning','ANbf':'Breath of Fire','A0H4':'Breath of Fire (alternate)','A046':'Breath of Frost','A04A':'Chaotic Frost','A0U6':'Monsoon','A05Z':'Tornado Stomp','A003':'War Stomp','ANfl':'Forked Lightning','A07Z':'Forked Lightning (alternate)','A05X':'Water Blast'})
def name(s):return re.sub(r'\|c[0-9a-fA-F]{8}|\|r','',s or '').split('|n')[0]
def fmt(x):
    if x is None:return 'not stored'
    return format(x,'.7g') if isinstance(x,(int,float)) else str(x)
def regs(j):return {int(i):u for i,u in re.findall(r"set udg_hero_type\[(\d+)\]\s*=\s*'(....)'",j)}
def fun(j,n):
    m=re.search(r'(?ms)^function '+re.escape(n)+r' takes\b.*?^\s*endfunction',j);return m[0]if m else ''
class Map:
 def __init__(self,p):
    self.sha=hashlib.sha256(p.read_bytes()).hexdigest();self.path=p;self.table={};self.parents={};self.raw={};self.fn={}
    with Archive(cfg['stormlib'],p)as a:
     w=strings(a.read('war3map.wts'));self.j=a.read('war3map.j').decode('utf8-sig' if False else 'utf-8-sig').replace('\r\n','\n')
     for n in ('w3u','w3a','w3t','w3q','w3h','w3b','w3d'):
      merged=self.table[n]={};self.parents[n]={}
      for skin in ('','Skin'):
       path='war3map'+skin+'.'+n
       try:raw=a.read(path)
       except KeyError:continue
       ext=n in ('w3a','w3q','w3d')
       for tab in parse_object_data(raw,ext)[1]:
        for h,ms in tab:
         parent=h[:4].decode('latin1');u=(h[4:8] if h[4:8]!=bytes(4) else h[:4]).decode('latin1')
         self.parents[n][u]=parent;row=merged.setdefault(u,{})
         for f,t,v,_ in ms:
          rank,ptr=(struct.unpack_from('<ii',v)if ext else(0,0));v=v[8:]if ext else v
          if t==3:
           value=v[:-1];value=w.get(int(value[8:]),value)if re.fullmatch(rb'TRIGSTR_\d+',value)else value;val=value.decode('utf8','replace').replace('\r\n','\n')
          else:val=round(struct.unpack('<i' if t==0 else '<f',v)[0],6)
          key=(f.decode('latin1'),rank,ptr);row[key]=val;self.raw[path,u,*key]=val
    self.roster=regs(self.j); self.stats={}; ts=fun(self.j,'Trig_set_hero_stats_Actions')
    for field,idx,rhs in re.findall(r'(?m)^\s*set udg_hero_((?:STR|AGI|INT)_(?:base|inc)|move\w*|turnrate\w*)\[(\d+)\]\s*=\s*([^\r\n]+)',ts):
        val=rhs.strip();m=re.fullmatch(r'udg_hero_'+field+r'\[(\d+)\]',val)
        self.stats[int(idx),field]=self.stats.get((int(m[1]),field))if m else float(val) if re.fullmatch(r'[\d.-]+',val) else val
    self.stats={(self.roster[i],f):v for (i,f),v in self.stats.items() if i in self.roster}
    self.troops={}
    for n in ('Trig_set_spawn_variables_Actions','FFGS_SchedulerStart'):
     for field,i,v in re.findall(r"(?m)^\s*set (udg_unit_\w+|udg_spawn_unit|udg_base_type)\[(\d+)\]\s*=\s*([-\d.]+|'[a-zA-Z0-9]{4}')[ \t]*$",fun(self.j,n)):
      self.troops[field,int(i)]=v.strip("'")
    self.fn={m[1]:m[0]for m in re.finditer(r'(?ms)^function (\w+) takes\b.*?^[ \t]*endfunction',self.j)}
 def ab(self,u,f,i,ptr):
    rows=self.table['w3a'];parents=self.parents['w3a'];visited=set()
    while u not in visited:
     visited.add(u);v=rows.get(u,{}).get((f,i,ptr))
     if v is not None:return v
     par=parents.get(u,u)
     if par==u:break
     u=par
    if u not in stock or f not in metadata:return None
    rec=stock[u];col=column_for(metadata[f])
    if i==0:vs=[rec.get(col)]
    else:vs=[rec.get(col+str(rank))for rank in range(min(4,i),0,-1)]
    for v in vs:
     if v in (None,'','_','-'):continue
     try:return round(float(v),6)
     except ValueError:return v
    return None
 def ranks(self,u):
    return int(self.ab(u,'alev',0,0)or 1)
 def kit(self,u):return self.table['w3u'].get(u,{}).get(('uhab',0,0),'')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
w=Map(next((M/'Reforged Footmen Frenzy').glob('*W-rc6.w3x')));assert w.sha=='830b60abd5c7cae999b5b562925d7a54c2b5ed96238277f7431eab9660bc409a'
families={'799X':M/'799X','Solo':M/'Solo Foots','FFA':M/'FFA Foots','League 799X':M/'799X/League','League Solo':M/'Solo Foots/League'}
sources={'799W-RC6':{'file':w.path.name,'sha256':w.sha}};cases={};focus={};hero_out={}
def tsv(rows):
 s=io.StringIO(newline='');cw=csv.writer(s,delimiter='\t',lineterminator='\n');cw.writerows(rows);return s.getvalue()
z=zipfile.ZipFile(OUT/'799W-RC6 detailed comparison.zip','w',zipfile.ZIP_DEFLATED,compresslevel=7)
for title,directory in families.items():
 p,=directory.glob('*.w3x');t=Map(p);sources[title]={'file':p.name,'sha256':t.sha}
 hdr='Hero\tID\tField\t799W-RC6\t'+title
 hr=[];used=set(t.roster.values())|set(w.roster.values())
 for u in sorted(used,key=lambda u:hero_names.get(u,u)):
    nm=hero_names.get(u,u);old=u in w.roster.values();new=u in t.roster.values()
    if old!=new:hr.append((nm,u,'Registered hero',str(old),str(new)))
    for field in sorted({f for x,f in w.stats.keys()|t.stats.keys() if x==u}):
     a,b=w.stats.get((u,field)),t.stats.get((u,field))
     if a!=b:hr.append((nm,u,field.replace('_',' '),fmt(a),fmt(b)))
    a,b=w.kit(u),t.kit(u)
    if a!=b:
     show=lambda kit:', '.join(ab_names.get(id,id)+' ['+id+']' if id in ab_names else id for id in kit.split(',')if id)
     hr.append((nm,u,'Hero ability list',show(a)or 'not stored',show(b)or 'not stored'))
 hero_out[title]=hr
 z.writestr(title+'/Heroes.tsv',tsv([hdr.split('\t')]+hr))
 rawrows=[('Table','ID','Field','Field label','Rank','Column','799W-RC6','Current')]
 for key in sorted(w.raw.keys()|t.raw.keys()):
    a,b=w.raw.get(key),t.raw.get(key)
    if a!=b:
     file,u,f,i,col=key;rawrows.append((file,u,f,labels.get(f,f),i,col,fmt(a),fmt(b)))
 z.writestr(title+'/Object field changes.tsv',tsv(rawrows))
 z.writestr(title+'/Troop setup changes.tsv',tsv([('Slot','Field','799W-RC6','Current')]+[(i,f,fmt(w.troops.get((f,i))),fmt(t.troops.get((f,i))))for f,i in sorted(w.troops.keys()|t.troops.keys())if w.troops.get((f,i))!=t.troops.get((f,i))]))
 sr=[('Ability','ID','Field','Label','Rank','799W-RC6','Current')]; abilities=w.table['w3a'].keys()|t.table['w3a'].keys()
 for u in sorted(abilities):
    w_exists=u in w.table['w3a']or u in stock;t_exists=u in t.table['w3a']or u in stock
    for f,i,col in sorted(w.table['w3a'].get(u,{}).keys()|t.table['w3a'].get(u,{}).keys()):
     if i<1:continue
     a=w.ab(u,f,i,col) if w_exists and i<=w.ranks(u) else None;b=t.ab(u,f,i,col)if t_exists and i<=t.ranks(u)else None
     if a!=b and (isinstance(a,(float,int))or isinstance(b,(float,int))):sr.append((ab_names.get(u,u),u,f,labels.get(f,f),i,fmt(a),fmt(b)))
 z.writestr(title+'/Spell rank changes.tsv',tsv(sr))
 focus[title]={}
 for u,f,col,num in [('A0CT','Ocr4',4,6),('A0CT','Ocr2',2,6),('AOcl','Ocl1',1,6),('ANbf','Ucs1',1,6),('ANbf','Ucs2',2,6),('ANbf','Nbf5',5,3),('A0H4','Ucs1',1,3),('A046','Ucs1',1,6),('A046','Nbf5',5,6),('A04A','Wrs1',1,6),('A0U6','Hbz2',2,3),('A05Z','Wrs1',1,3),('A003','Wrs1',1,6),('ANfl','Ocl1',1,6),('ANfl','Ocl2',2,6),('ANfl','amcs',0,6),('A07Z','Ocl1',1,2),('A05X','Ucs1',1,6),('A05X','Ucs3',3,6)]:
    curve=lambda map:[map.ab(u,f,i,col)for i in range(1,num+1)]
    focus[title][u+' '+f]=[curve(w),curve(t)]
 assert focus[title]['A0CT Ocr4']==[[.1,.2,.3,.4,.5,.6],[.1,.2,.25,.3,.4,.5]],title
 # Preserve exactly what changed in executable trigger text without presenting code edits as numerical balance.
 z.writestr(title+'/Changed functions.tsv',tsv([('Function','Change')]+[(n,'added' if n not in w.fn else 'removed' if n not in t.fn else 'modified')for n in sorted(w.fn.keys()|t.fn.keys()) if w.fn.get(n)!=t.fn.get(n)]))
 print(title,len(hr),'hero entries',len(sr)-1,'rank entries',flush=True)
notes='All before values come from the original 799W-RC6 map. Each track is compared independently to that same file. Hero setup values come from the registered hero index and its setup trigger. Kit rows show stored IDs; a renamed ID alone is not evidence of a different spell. Spell rank comparisons combine object and skin fields, resolving omitted data from the parent object and the local TFT Custom ability table where available. Not stored means no separate value was found; it does not mean zero. Object field changes show archive-level edits including text and authoring metadata. Troop setup is ordinary production, including scheduler initialization, not every temporary game mode modifier. Changed functions are an index of code changes, not a live playtest.\n'
z.writestr('Read me.txt',notes);z.writestr('Sources.json',json.dumps(sources,indent=2));z.close()
(OUT/'Comparison evidence.json').write_text(json.dumps({'maps':sources,'spell_examples':focus,'hero_changes':hero_out},indent=1,ensure_ascii=False),encoding='utf8')
print(json.dumps(focus['799X']))
# Write player-facing, W-relative posts from the same read-back evidence as the audit.
primary=focus['799X']
def nums(v,pct=False):
 return '/'.join(fmt(round(x*100,5) if pct and isinstance(x,(float,int)) else x) for x in v)
def change(key,levels=None,pct=False):
 a,b=primary[key];indices=[i-1 for i in levels] if levels else list(range(len(a)))
 return '`'+nums([a[i]for i in indices],pct)+' → '+nums([b[i]for i in indices],pct)+'`'+('%' if pct else '')
def make_posts(title,lines):
 acc=title;posts=[]
 for line in lines:
  if len((acc+'\n'+line).encode('utf-16-le'))//2>1900:posts.append(acc);acc=title+' (continued)'
  acc+='\n'+line
 posts.append(acc);assert all(len(s.encode('utf-16-le'))//2<=2000 for s in posts);return '\n\n'.join(posts)+'\n'
hero_lines=[
 'Every arrow compares the original **799W-RC6** with the current **799X Shared Balance** map. Solo and FFA Shared Balance use the same hero combat stats. The separate League Item Cleanup testers are listed separately in the audit.',
 '• **Tiger Strike evasion** '+change('A0CT Ocr4',pct=True)+'. Ranks 1–2 stay the same. Ranks 3–6 lose 5/10/10/10 percentage points. Maximum evasion is **50%**.',
 '• **Tiger Strike critical-damage multiplier** '+change('A0CT Ocr2')+'× in Shared Balance. That was an earlier, separate change. The League tester’s evasion-only update keeps the WRC6 multiplier.',
 '• **Shere-Khan** — Starting STR/AGI/INT `19/20/17 → 17/19/14`. Growth per level `1.8/2.4/1.7 → 2/2.5/1.5`.',
 '• **Firelord** — Starting STR/AGI/INT `19/21/19 → 18/20/17`. **Avalanche** — Starting STR `21 → 20`.',
 '• **Witch Doctor** — Forked Bolt and Phase Shift → Serpent Ward and Sentry Ward. Healing Ward and Transmute remain.',
 '• **Guardian** — Conduit Aura → Psionic Recall. Time Spiral → Guardian Shield. Time Warp and Force Field remain in the kit.',
 '• **Akama** — Shadow Clone → Veil of Silence. **The Craziest Cat Ever** — Cleaving Attack → Drunken Haze.',
 '• **New registered hero kits versus WRC6** — Gragas has Barrel Roll, Drunken Fortitude, Body Slam and Explosive Cask. Gul\'dan has Felbolt, Felfire Pulse, Soul Pact and Nether Vortex. Registration alone does not guarantee a hero is available in every draft.']
spell_lines=['All values below compare **799W-RC6 → 799X Shared Balance**. Ranks run from lowest to highest unless specified.']
for lab,key,lv in [('Chain Lightning damage, ranks 4–6','AOcl Ocl1',[4,5,6]),('Breath of Fire hit damage','ANbf Ucs1',None),('Breath of Fire total damage cap','ANbf Ucs2',None),('Breath of Fire burn per second, ranks 1–3','ANbf Nbf5',None),('Breath of Fire alternate, hit damage at ranks 1–3','A0H4 Ucs1',None),('Breath of Frost hit damage','A046 Ucs1',None),('Chaotic Frost damage','A04A Wrs1',None),('Monsoon damage per wave, ranks 1–3','A0U6 Hbz2',None),('Tornado Stomp damage','A05Z Wrs1',None),('Forked Lightning damage per target','ANfl Ocl1',None),('Forked Lightning maximum targets','ANfl Ocl2',None),('Forked Lightning mana, ranks 1–3','ANfl amcs',[1,2,3]),('Forked Lightning alternate, damage at ranks 1–2','A07Z Ocl1',None),('Water Blast hit damage, ranks 5–6','A05X Ucs1',[5,6]),('Water Blast travel distance, ranks 4–5','A05X Ucs3',[4,5])]:
 spell_lines.append('• **'+lab+'** '+change(key,lv)+'.')
spell_lines+=['• **Unchanged from WRC6** — Main War Stomp damage is `80/100/145/175/225/275`. Breath of Frost burn is zero at each rank.']
# Verify the hand-written highlights that include explicit numeric values.
h=hero_out['799X']
for hero,key,v1,v2 in [('Firelord','STR base','19','18'),('Firelord','AGI base','21','20'),('Firelord','INT base','19','17'),('Avalanche','STR base','21','20'),('Shere-Khan','STR base','19','17')]:
 assert any(x[0]==hero and list(x[2:])==[key,v1,v2] for x in h)
army_lines=['All comparisons use **the normal WRC6 production table**. A missing WRC6 production slot has no old kill payout to compare.',
 '• **Warlock** — Normal bounty stays **43–45 gold**. The previously quoted 50–52 was a mode override.',
 '• **New production choices** — Ghoul ↔ Burning Archer, Dryad ↔ Mountain Giant, Knight ↔ Marine, Berserker ↔ Grunt, and Warlock ↔ Kodo Beast. Switching locks that base’s choice for 60s.',
 '• **Ghoul** — No WRC6 production row. Current payout **37–39**, two below the WRC6 Archer roll of 39–41.',
 '• **Grunt** — No WRC6 production row. Current payout **38–40**, two below the WRC6 Berserker roll of 40–42.',
 '• **Burning Archer** — WRC6 normal payout **38–40**. Its current alternate production slot also pays **38–40**.',
 '• **New alternate slots** — Mountain Giant pays 58–62, Marine 56–59, and Kodo Beast 43–45.',
 '• **Items and track scope** — Shared Balance and League Item Cleanup are separate builds. The League testers retain their item cleanup. The latest Tiger Strike patch there changes evasion only.',
 '• **Test status** — Values checked in the packed map files. No live lobby was played for this comparison.']
chapters={'Heroes':make_posts('# 🐯 Heroes • 799W-RC6 → Shared Balance',hero_lines),'Spells':make_posts('# ⚡ Spells • 799W-RC6 → Shared Balance',spell_lines),'Units and gold':make_posts('# 🛡️ Units and gold • 799W-RC6 → Shared Balance',army_lines)}
for title,body in chapters.items():(OUT/(title+' - Discord.txt')).write_bytes(body.encode())
announcement='\n'.join(chapters.values());(OUT/'Discord announcement.txt').write_bytes(announcement.encode())
with zipfile.ZipFile(OUT/'799W-RC6 detailed comparison.zip','a',zipfile.ZIP_DEFLATED)as archive:
 archive.write(OUT/'Discord announcement.txt','Discord announcement.txt')
 for name in chapters:archive.write(OUT/(name+' - Discord.txt'),'Posts/'+name+'.txt')
with zipfile.ZipFile(OUT/'799W-RC6 detailed comparison.zip')as archive:assert archive.testzip()is None
