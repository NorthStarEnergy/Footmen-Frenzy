"""Refresh current wiki guides from verified maps. Leave historical editions intact."""
import html
import json
from pathlib import Path
import re
import sys
from stage import Map, Archive, ROOT, SHA, FAMILIES

dst=Path(sys.argv[1])
site=Path(sys.argv[2])
guides=site/'hero-guides'
dll=json.loads((ROOT/'tools.local.json').read_bytes())['stormlib']
url='https://foots.northstarenergy.ca/hero-guides/roster'
def lines(s):
    return re.sub(r'\|c[0-9a-fA-F]{8}|\|r','',s).replace('|n','\n')
def rich(s):
    return '<br>'.join(html.escape(x.strip()) for x in lines(s).splitlines() if x.strip())
def rank_info(r,id,n,t):
    return rich(t)+('<br><strong>Wolf form · Pounce</strong><br>'+rich(r['pounce'][n-1]) if id=='A0W2' else '')
def ranks(r,id):
    return '\n\n'.join('**Rank '+str(i)+'**<br>\n'+rank_info(r,id,i,t) for i,t in enumerate(r['ranks'][id],1))

reports={}
for k,fam in FAMILIES.items():
    r=json.loads((dst/'projects'/k/'checked.json').read_bytes())
    assert len(r['pounce'])==3
    test=dst/'build'/k/r['map']
    assert SHA(test.read_bytes())==r['sha256']
    with Archive(dll,test) as a:
        d=Map(a)
    # Include the unchanged Akama alongside the 88 reviewed heroes.
    r['heroes']['E00Z']=d.kit('E00Z')
    r['picks']['E00Z']=d.val('E00Z','utub')+'|nNormal start and growth per level|nSTR 20 +2.2 (primary)|nAGI 20 +2|nINT 18 +1.8'
    for id in d.kit('E00Z'):
        r['ranks'][id]=[d.val(id,'aub1',n) for n in range(1,d.val(id,'alev')+1)]
        r['titles'][id]=d.name(id)
    reports[k]=r
    p=guides/(k+'.md')
    sections=re.split(r'(?m)^## ',p.read_text('utf8'))
    introduction=sections[0].splitlines()[0]
    page=[introduction,'Installed build '+r['map']+'. SHA256 '+chr(96)+r['sha256']+chr(96)+'.',
          '[Search the 89 starting heroes and their spells]('+url+'). Pick stats use the normal hero setup. Rank text includes scripted tooltip overrides. Other stored forms are marked separately. Verification was static.']
    found=set()
    for block in sections[1:]:
        header,content=block.split('\n',1)
        u=re.search(r'\((....)\)',header)[1]
        page.append('## '+header)
        if u not in r['heroes']:
            # Keep original stored kits, updating only references to shared spells.
            page.append('Outside the normal starting pool.')
            content=content.lstrip().removeprefix('Outside the normal starting pool.')
            for sub in re.split(r'(?m)^### ',content):
                if not sub.strip():continue
                m=re.match(r'([^\n]+ \((....)\))\n',sub)
                if m:
                    page.append('### '+m[1])
                    page.append(ranks(r,m[2]) if m[2] in r['ranks'] else sub[m.end():].strip())
                else:page.append(sub.strip())
            continue
        assert u not in found
        found.add(u)
        page.append('**Selectable**  ·  [Open hero card]('+url+'#'+u+')')
        page.append(rich(r['picks'][u]))
        for id in r['heroes'][u]:
            page.append('### '+r['titles'][id]+' ('+id+')')
            if id=='ALDR':page.append('The extra healing is paid once per qualifying enemy tick after damage reduction and is capped at missing health.')
            page.append(ranks(r,id))
    assert found==set(r['heroes'])
    p.write_text('\n\n'.join(page)+'\n','utf8')

ref=reports['799x']
for r in reports.values():
    for key in ('heroes','picks','titles','ranks','pounce'):assert r[key]==ref[key]

p=guides/'summon-audit.md'
blocks=re.split(r'(?m)^### ',p.read_text('utf8'))
page=[blocks[0].replace('Hero Tooltips builds','Hero Trigger Fixes builds').strip()]
for section in blocks[1:]:
    label=section.splitlines()[0]
    r=reports[label.lower()]
    page+=['### '+label,'Installed map SHA256 '+chr(96)+r['sha256']+chr(96)+'.']
    seen=set()
    def rows(id):
        return '\n'.join('- **Rank '+str(n)+'.** '+rank_info(r,id,n,txt) for n,txt in enumerate(r['ranks'][id],1))
    for part in re.split(r'(?m)^#### ',section)[1:]:
        hdr,_,body=part.partition('\n')
        id=re.search(r'\((....)\)',hdr)[1]
        seen.add(id)
        page+=['#### '+hdr,rows(id) if id in r['ranks'] else body.strip()]
    for id in ('A09D','A0NF','ANdo','ANlm','AUin','A0HT','A0DK','ANs1','ANs2','A0OH','ANba','AUls','A0KT'):
        if id not in seen:page+=['#### '+r['titles'][id]+' ('+id+')',rows(id)]
p.write_text('\n\n'.join(page)+'\n','utf8')

p=site/'current-builds.html'
s=p.read_text('utf8')
s=re.sub(r'(?:<h2>Hero (?:Tooltips|Trigger Fixes) builds</h2><p>.*?</p>)?<h2 id="akama">.*?</h2>',
         '<h2>Hero Trigger Fixes builds</h2><p><a href="hero-guides/roster.html"><strong>Search all 89 starting heroes and their spells</strong></a>. Craggy Exterior can now retaliate against ranged attackers up to 400 units away. Fury Dive always uses 225 base damage at rank 1, even during Pounce. Each wolf form’s Pounce is listed under Ancestral Spirit. All three builds share these changes.</p><h2 id="akama">Akama</h2>',s,count=1)
p.write_text(s,'utf8')

page=['''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Starting heroes | Footmen Frenzy</title>
<style>
:root{color-scheme:dark;background:#111922;color:#edf2f6;font:17px/1.5 system-ui,sans-serif}
main{max-width:54rem;margin:auto;padding:1.5rem}
h1,h2{line-height:1.1}h1{margin:.5rem 0;font-size:clamp(2.2rem,6vw,3.5rem)}
a,summary{color:#ffe191}p{max-width:70ch}label{display:block;font-weight:600}
input{box-sizing:border-box;font:inherit;padding:.6rem .9rem;border:1px solid #7c94a8;border-radius:.4rem;width:100%}
summary{cursor:pointer;font-weight:650;padding:.8rem 1rem}
small,.muted,summary span{color:#b7cbd9;font-weight:400}
summary span{display:block;margin-left:1.2rem;font-size:.88rem}
.hero{background:#1c2936;border:1px solid #334958;border-radius:.4rem;margin:.45rem 0;scroll-margin-top:1rem}
.inside{padding:0 1rem 1rem}.spell{border-top:1px solid #486070}.spell summary{padding-inline:0;color:#93dfcf}
dl{margin:0}dt{font-weight:650}dd{margin:.2rem 0 1rem}input:focus-visible,summary:focus-visible,a:focus-visible{outline:3px solid #77daf7}
@media(min-width:45rem){dl{display:grid;grid-template-columns:5rem 1fr;gap:.6rem}dd{margin-top:0}}
</style></head><body><main>
<a href="../current-builds.html">Footmen Frenzy · Current builds</a>
<h1>Starting heroes</h1>
<p>799X, Solo and FFA share these 89 hero kits. Open a hero for normal starting attributes, growth and attack targets. Open a spell for its values at each rank.</p>
<details><summary>What changed in the Hero Trigger Fixes builds?</summary>
<p>Avalanche’s Craggy Exterior has a 20% chance to retaliate against a ranged attacker up to and including 400 units away. Melee retaliation is unchanged.</p>
<p>Fury Dive deals 225, 325 or 425 base damage by rank. Each wolf’s Pounce deals 75, 100 or 175 damage in a 225 radius, depending on the form. The spells now track their casters separately, so Pounce cannot alter Fury Dive’s damage. Verification used the map files. Warcraft III was not run.</p></details>
<label for="search">Find a hero or spell</label>
<input id="search" type="search" placeholder="Try Archangel or Holy Light">
<p class="muted" id="count" aria-live="polite">89 heroes</p>''']
names={u:lines(s).splitlines()[0].split('  •  ')[0].split('  -  ')[0] for u,s in ref['picks'].items()}
for u in sorted(names,key=lambda u:names[u].casefold()):
    kit=sorted(ref['heroes'][u],key=lambda a:len(ref['ranks'][a])==3)
    spells=' · '.join(html.escape(ref['titles'][a])+(' (Pounce)' if a=='A0W2' else '') for a in kit)
    page.append(f'<details class="hero" id="{u}"><summary>{html.escape(names[u])}<span>{spells}</span></summary><div class="inside"><p>{rich(ref["picks"][u])}</p>')
    for a in kit:
        title=html.escape(ref['titles'][a])+(' · Ultimate' if len(ref['ranks'][a])==3 else '')
        page.append('<details class="spell"><summary>'+title+'</summary><dl>')
        for n,s in enumerate(ref['ranks'][a],1):page.append('<dt>Rank '+str(n)+'</dt><dd>'+rank_info(ref,a,n,s)+'</dd>')
        page.append('</dl></details>')
    page.append('<a href="#'+u+'">Link to this hero</a></div></details>')
page.append('''<script>
const search=document.getElementById('search'), cards=[...document.querySelectorAll('.hero')];
const norm=s=>s.toLowerCase().replace(/[^a-z0-9]/g,'');
function filter(){
 const q=norm(search.value);
 for(const c of cards)c.hidden=!norm(c.firstElementChild.textContent+' '+c.id).includes(q);
 const n=cards.filter(c=>!c.hidden).length;
 document.getElementById('count').textContent=n ? n+(n===1?' hero':' heroes') : 'No matches. Try another hero or spell.';
}
function jump(){
 const card=cards.find(c=>c.id===location.hash.slice(1));
 if(card){search.value='';filter();card.open=true;card.scrollIntoView();}
}
search.addEventListener('input',filter);window.addEventListener('hashchange',jump);filter();jump();
</script></main></body></html>''')
(guides/'roster.html').write_text('\n'.join(page),'utf8')
