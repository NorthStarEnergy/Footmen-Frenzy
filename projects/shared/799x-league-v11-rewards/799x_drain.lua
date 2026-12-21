T.lobby()
T.boot()
local a,b=T.unit(1,"E00Z"),T.unit(2,"E00Z")
local target=T.unit(4,"hfoo")
local i=GetUnitUserData(a)
local k=GetUnitUserData(b)
T.check("two different caster indices",function() T.ok(i>0 and k>0 and i~=k,"indexed") end)
local wa,wb=CreateTrigger(),CreateTrigger()
AkamaDrainHero[i],AkamaDrainHero[k]=a,b
AkamaDrainWatch[i],AkamaDrainWatch[k]=wa,wb
AkamaDrainPulse[i],AkamaDrainPulse[k]=10,10
local watcher,event,amount=wa,EVENT_UNIT_DAMAGING,10
GetTriggerUnit=function() return target end
GetEventDamageSource=function() return a end
GetTriggeringTrigger=function() return watcher end
GetEventDamage=function() return amount end
GetTriggerEventId=function() return event end
BlzGetEventIsAttack=function() return false end
BlzGetEventDamageType=function() return DAMAGE_TYPE_MAGIC end
BlzGetEventAttackType=function() return ATTACK_TYPE_NORMAL end
local hp={[a]=50,[b]=50,[target]=200}
GetWidgetLife=function(u) return hp[u] end
GetUnitState=function() return 100 end
SetWidgetLife=function(u,v) hp[u]=v end
local function hit(n)
 amount=n
 for _,e in ipairs({EVENT_UNIT_DAMAGING,EVENT_UNIT_DAMAGED}) do
  event=e
  for _,w in ipairs({wa,wb}) do watcher=w AkamaDrainDamage() end
 end
end
hit(10)
T.check("own pulse heals once while another Akama watches",function() T.eq(hp[a],52,"caster") T.eq(hp[b],50,"other") end)
hit(17)
T.check("other damage grants no bonus",function() T.eq(hp[a],52,"unrelated hit") end)
