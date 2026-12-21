import re,subprocess
from pathlib import Path as P
base=P('tests/simulation/scenarios')
dest=P('build/cases')
dest.mkdir(exist_ok=True)
cases='ar_repeat ar_replacement claimed_offer cleanup_idle damage_table fourth_hill gold_lock gold_open handoff_rage leaver_reminders same_team_hill team_shops team_gold legacy_xp w_xp spawn_xp w_bounty alchemist_bounty berserker_regen fort_militia mode_pub pub_wave_limit mode_pro mode_pro_5colos'.split()
for path in [base/('799x_'+x+'.lua') for x in cases]+list(base.glob('799x_private_*.lua'))+[base/'neutral_hill.lua']:
 a=path.read_text()
 if '_private_' in path.name:a=a.replace(',140,',',100,').replace('T.ok(FFR4_PoolingAllowed(),"pool")','T.ok(not FFR4_PoolingAllowed(),"pool locked")')
 if 'mode_pro' in path.name:
  a=a.replace('M.checkTaverns("SD")','').replace('M.checkStart(gold, 140)','M.checkStart(gold, 100)')
  a=a[:a.index('T.check("Pro opens')]+'T.eq(udg_t_trading,230,"pool delay")\nM.checkTaverns("SD")\nM.checkPoolAfter230()\n'+a[a.index('T.check("tied' if '5colos' not in path.name else 'T.check("5 colossal'):]
 if 'fort_militia' in path.name:a=a.replace('actual[idx], 0','actual[idx], 3').replace('1.222222222','1.1')
 (dest/path.name).write_text(a)
(dest/'799x_impact.lua').write_text("""
T.lobby()
T.boot()
local u=T.unit(1,"E011")
local e=T.unit(4,"hfoo")
local a=T.unit(2,"hfoo")
local damage={}
UnitDamageTargetBJ=function(source,target,amount) damage[target]=(damage[target] or 0)+amount end
GetUnitsInRangeOfLocAll=function() local g=CreateGroup() GroupAddUnit(g,e) GroupAddUnit(g,a) return g end
UnitAddAbility(u,FourCC('ADEC'))
for rank=1,6 do
 SetUnitAbilityLevel(u,FourCC('ADEC'),rank)
 damage={}
 NS_DecoyImpact(u,Location(0,0))
 T.check("impact rank "..rank,function() T.eq(damage[e],25*rank,"enemy damage") T.eq(damage[a],nil,"friendly") end)
end
""")
for path in sorted(dest.glob('*.lua')):
 r=subprocess.run(['.tools/lua/lua53.exe','tests/simulation/run.lua','data/common.j','build/lua','799x',str(path)],capture_output=True,text=True)
 print(path.name,r.returncode,r.stdout,r.stderr,flush=True)

