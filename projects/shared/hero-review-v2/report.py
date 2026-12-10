from pathlib import Path
import json,re,collections,difflib,html
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'reports/Hero Review v2'
old=json.loads(next((ROOT/'reports/every-hero-spell').glob('RC6-*.json')).read_bytes());new=json.loads((OUT/'current.json').read_bytes())
base=(OUT/'Object comparison.html').read_text(encoding='utf8');parts=[];esc=html.escape
parts.append('<h2>Scripted spell changes</h2><p>Numeric arrays show complete stored progressions. Expand each entry for the source difference. These supplement the object tables above.</p>')
seen=set()
for hero in json.loads((ROOT/'reports/every-hero-spell/Spell audit.json').read_bytes()):
 for spell in hero['spells']:
  for item in spell['scripts']:
   fn=item['name']
   if fn in seen:continue
   seen.add(fn);a=old['functions'].get(fn,{}).get('body','');b=new['functions'].get(fn,{}).get('body','')
   if a==b:continue
   av,bv=collections.defaultdict(dict),collections.defaultdict(dict)
   for text,target in [(a,av),(b,bv)]:
    for var,r,n in re.findall(r'set (\w+)\[(\d+)\]\s*=\s*(-?\d+(?:\.\d+)?)',text):target[var][int(r)]=n
   parts.append('<details><summary>'+esc(hero['name']+' / '+spell['name'])+'</summary><small>'+esc(fn)+'</small>')
   for var in av.keys()|bv.keys():
    ranks=sorted(av[var].keys()|bv[var].keys())
    parts.append('<p>'+esc(var)+': '+esc(' / '.join(av[var].get(r,'-') for r in ranks))+' &rarr; '+esc(' / '.join(bv[var].get(r,'-') for r in ranks))+'</p>')
   parts.append('<pre>'+esc('\n'.join(difflib.unified_diff(a.splitlines(),b.splitlines(),fromfile='RC6',tofile='Current',lineterm='')))+'</pre></details>')
base=base.replace('<h2>Source and validation</h2>',''.join(parts)+'<h2>Source and validation</h2>')
(OUT/'Changelog.html').write_text(base,encoding='utf8')
print('Complete object progressions and scripted-change appendix saved')
