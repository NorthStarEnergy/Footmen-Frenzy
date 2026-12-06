"""Read back the packed maps and check shared spells, hero kits, recruitment and gold."""
from pathlib import Path
import re, json, struct,sys
import stage_shared_balance as b
from restore_rc6_item_text import strings
def verify():
    out={};troops={};hero_stats={}
    for k,f in b.families.items():
        p=b.stage/'build'/k/(f+' Shared Balance.w3x')
        with b.ar(p) as a:
            T=b.Tables(a);gold=b.funcs(b.hp.decode(a.read('war3map.j')));D=b.damage_rows(T)
            for (u,field,i),v in b.damage.items():
                found=[x for (n,xu,xf,xi),(_,x) in D.items()if (xu,xf,xi)==(u,field,i)]
                assert found and all(x==v for x in found),(k,u,field,i,v,found)
            source=gold['Trig_set_spawn_variables_Actions']+ ('\n'+gold['FFGS_SchedulerStart'] if k=='799x' else '')
            troops[k]={(field,int(i)):v for field,i,v in re.findall(r"(?m)^[ \t]*set udg_(unit_\w+|base_type|spawn_unit)\[(\d+)\]\s*=\s*([-\d.]+|'[A-Za-z0-9]{4}')",source)}
            registered=b.hp.reg(b.hp.decode(a.read('war3map.j')))
            hero_stats[k]={(registered.get(int(i),i),field):float(v)for field,i,v in re.findall(r'set udg_hero_(\w+)\[(\d+)\]\s*=\s*([-\d.]+)',gold['Trig_set_hero_stats_Actions']) if field.startswith(('INT','AGI','STR','move','turnrate'))}
            for n in ('Trig_set_spawn_variables_Actions','Trig_MODE_set_bounties_Actions','Trig_Bounty_Timer_1_Actions','FFGS_SchedulerStart'):
                if n not in gold:continue
                assert b.bounty(gold[n])==gold[n],(k,n)
            for n in ('Trig_set_spawn_variables_Actions','FFGS_SchedulerStart'):
                if n not in gold:continue
                m=b.matrix(gold[n])
                for i,expected in [(10,42),(40,42),(17,36),(44,36),(54,37)]:
                    if ('base',i) in m:assert m['base',i]==expected,(k,n,i)
            check=lambda n,u,f:[(m[2][8:]if n.endswith('.w3a')else m[2])for m in T.entries[n][u][1][1]if m[0]==f]
            stats={}
            for u in set(b.hp.reg(b.ds).values()):
                if u not in T.entries['war3map.w3u']:continue
                mp={v:a for a,v in b.hp.ALIAS.items()} if k!='799x' else {}
                ms=T.entries['war3map.w3u'][u][1][1]
                stats[u]=sorted((m[0].decode(), re.sub(rb'\b[A-Za-z0-9]{4}\b',lambda x:mp.get(x[0].decode(),x[0].decode()).encode(),m[2]).hex() if m[0] in (b'uabi',b'uhab') else m[2].hex()) for m in ms if m[0] in (b'uhab',b'uabi',b'ustr',b'ustp',b'uagi',b'uagp',b'uint',b'uinp',b'umvs',b'ua1c',b'ua1r',b'uhpm'))
            out[k]=stats
            for u in ['h00Z','h00L','h013','h00C','e00G','h02O','h02K','h041','h024','e013']:
                assert any(b'AXT' in v for f in (b'uabi',b'uabs') for n in ('war3map.w3u','war3mapSkin.w3u') if u in T.entries[n] for v in check(n,u,f)),(k,u)
            assert all(len(a.read(n))>1000 for n in (r'war3mapImported\Marine-SC2.mdx','MarineNew.blp'))
            assert all(D['war3map.w3a','AOcl','Ocl1',i][1]==v for i,v in [(4,275),(5,350),(6,580)])
            print(k,'verified',len(stats),'registered hero records,',len(b.damage),'spell fields, 10 production buildings, gold and Marine assets')
    for k in ('solo','ffa'):
        assert troops[k]==troops['799x'] and len(troops[k])==728,(k,'all 56 production slots')
        assert hero_stats[k]==hero_stats['799x'],(k,'registered hero stats')
        assert out[k]==out['799x'],(k,[u for u in out[k].keys()|out['799x'].keys() if out[k].get(u)!=out['799x'].get(u)][:25])
if __name__=='__main__':verify()
