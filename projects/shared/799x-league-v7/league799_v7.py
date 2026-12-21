"""Recreate League v7 from the validated 54-review League tree."""
from pathlib import Path
import re,shutil
root=Path(__file__).resolve().parents[3]
base=root/'build/fix32/rc3/opt3'
dest=root/'build/league799-v7'
if not dest.exists():
 shutil.copytree(base,dest,ignore=shutil.ignore_patterns('build','bin','obj','.git','__pycache__'))
def edit(name,fn):
 path=Path('projects/799x')/name
 data=(base/path).read_bytes()
 result=fn(data.decode('utf8').replace('\r\n','\n'))
 (dest/path).write_bytes(result.replace('\n','\r\n' if b'\r\n' in data else '\n').encode())
def objects(t):
 def record(match):
  c,b=match.groups()
  def field(key,v):
   nonlocal b
   b,n=re.subn(r'(?m)^('+re.escape(key)+r' \w+ = )[^\s]+(.*)$',lambda m:m[1]+str(v)+m[2],b)
   assert n==1,(c,key)
  for key,v in {'earc':{'udp1':.115},'esen':{'udp1':.2},'ngh2':{'ua1z':1800},'hmil':{'udef':3,'ua1c':1.1},'ucry':{'ua1z':1100},'n00U':{'ulev':20},'n01P':{'ulev':50}}.get(c,{}).items():field(key,v)
  if c=='ADEV':b=re.sub(r'(?m)^(?:Had1\.1\.1|aare\.1\.0) .*\n','',b)
  if c in ['AEbl','A0D5','A0LZ']:field('Ebl2.6.2',0)
  for i in [5,6]:
   for f,p in {'A0OE':[('Ucs1',1),('Ucs2',2),('Ucs3',3),('Ucs4',4),('aare',0)],'A0OF':[('Htb1',1),('amcs',0),('acdn',0)],'ADEC':[('Ncs1',1),('Ncs4',4)],'ANcr':[('amcs',0),('adur',0)],'AUdp':[('amcs',0)]}.get(c,[]):field(f'{f}.{i}.{p}',0)
  return '['+c+b
 return re.sub(r'(?ms)^\[(\w{4})(.*?)(?=^\[|\Z)',record,t)
for ext in ['w3a','w3u']:edit('objects/war3map.'+ext+'.txt',objects)
edit('project.json',lambda t:t.replace('"pro_open_s": 0','"pro_open_s": 230'))
def script(t):
 for slots,params in [([9,39],dict(HP=540,att_base=35,range=650)),([20,47],dict(HP=680,att_base=44,range=690)),([18,48],dict(armor=3,att_CD=1.1))]:
  for i in slots:
   for f,v in params.items():
    t,n=re.subn(rf'set udg_unit_{f}\[{i}\]=[\d.]+',f'set udg_unit_{f}[{i}]={v}',t)
    assert n==1
 t=t.replace('if FFR4Pro then\n        set udg_startgold=140','if FFR4Pro then\n        set udg_startgold=100')
 marker='function Trig_SovietSniper_Decoy_Bomb_Create_Bomb_Actions takes'
 t=t.replace(marker,"""function NS_DecoyImpact takes unit caster, location point returns nothing
    local group targets=GetUnitsInRangeOfLocAll(250.00, point)
    local real amount=25.00 * I2R(GetUnitAbilityLevel(caster, 'ADEC'))
    local unit target
    loop
        set target=FirstOfGroup(targets)
        exitwhen target == null
        call GroupRemoveUnit(targets, target)
        if IsUnitAliveBJ(target) and IsUnitEnemy(target, GetOwningPlayer(caster)) and not IsUnitType(target, UNIT_TYPE_STRUCTURE) and not BlzIsUnitInvulnerable(target) and not IsUnitType(target, UNIT_TYPE_MAGIC_IMMUNE) then
            call UnitDamageTargetBJ(caster, target, amount, ATTACK_TYPE_NORMAL, DAMAGE_TYPE_MAGIC)
        endif
    endloop
    call DestroyGroup(targets)
    set targets=null
endfunction

"""+marker)
 anchor='    call EnableTrigger(gg_trg_SovietSniper_Decoy_Bomb_Loop)\nendfunction'
 assert t.count(anchor)==1
 return t.replace(anchor,anchor.replace('endfunction','    call NS_DecoyImpact(udg_SovietSniper, udg_MissileFinish)\nendfunction'))
edit('src/war3map.j',script)
def strings(t):
 t=t.replace('Grants friendly units within 1,000 range +4.5 armor until 5:30 after the game starts.','Increases nearby allied armor until 5:30 after the game starts.')
 for rank,num in enumerate([9427,10021,10087,10149,10169,10175,11511]):
  text='Throw a decoy bomb that damages nearby enemies on landing, taunts them, then explodes after 2 seconds to deal additional damage and stun. Radius 250.'
  for i in ([rank] if rank else range(1,7)):
   text+=f'|n|cffffcc00Level {i}|r - Impact {25*i} / Explosion {[75,125,175,200,275,400][i-1]} / Stun {[0.5,0.75,1,1.25,1.5,2][i-1]}s'
  t,n=re.subn(rf'(?ms)(^STRING {num}\n[^{{]*\{{\n).*?^\}}',lambda m:m[1]+text+'\n}',t)
  assert n==1
 def adjust(m):
  a=m[0]
  for u,h,r in [('Wraith',680,690),('Banshee',540,650)]:
   if 'Spawned Units:|r '+u in a:
    for k,v in [('Health',h),('Range',r)]:a=re.sub(rf'{k}:\|r \d+',f'{k}:|r {v}',a)
  return a
 return re.sub(r'(?ms)^STRING \d+\n.*?^\}',adjust,t)
edit('src/war3map.wts',strings)

