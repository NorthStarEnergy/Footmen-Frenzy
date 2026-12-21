T.lobby({[1]={name="Alpha",team=0},[2]={name="Bravo",team=4},[4]={name="Delta",team=5},[5]={name="Echo",team=1},[7]={name="Foxtrot",team=6},[8]={name="Golf",team=2},[10]={name="Hotel",team=7},[12]={name="India",team=3}})
T.boot()
T.advance(2)
T.check("Naga armor does not overwrite switched Dryad",function()
 T.eq(udg_colossal_unit_armor_type[32],2,"Naga Summoner")
 T.eq(udg_unit_armor_type[32],1,"Dryad")
end)
local rec
local original=BalanceStats
local range=MF_SetAttackRange
local cd=BlzSetUnitWeaponRealField
local dmg=BlzSetUnitBaseDamage
local dice=BlzSetUnitDiceNumber
local armor=BlzSetUnitArmor
local hp=BlzSetUnitMaxHP
MF_SetAttackRange=function(u,r) if rec then rec.range=r end return range(u,r) end
BlzSetUnitWeaponRealField=function(u,f,i,val)
 if rec and f==UNIT_WEAPON_RF_ATTACK_BASE_COOLDOWN then rec.cd=val end
 return cd(u,f,i,val)
end
BlzSetUnitBaseDamage=function(u,v,i) if rec then rec.damage=v end return dmg(u,v,i) end
BlzSetUnitDiceNumber=function(u,v,i) if rec then rec.dice=v end return dice(u,v,i) end
BlzSetUnitArmor=function(u,v) if rec then rec.armor=v end return armor(u,v) end
BlzSetUnitMaxHP=function(u,v) if rec then rec.hp=v end return hp(u,v) end

local capture
BalanceStats=function(u,idx,pn,slot)
 rec={id=GetUnitTypeId(u)}
 original(u,idx,pn,slot)
 rec.level=BlzGetUnitIntegerField(u,UNIT_IF_LEVEL)
 rec.defense=BlzGetUnitIntegerField(u,UNIT_IF_DEFENSE_TYPE)
 T.eq(BlzGetUnitIntegerField(u,UNIT_IF_GOLD_BOUNTY_AWARDED_BASE),udg_unit_bounty_base[slot],"bounty by slot")
 capture=rec
 rec=nil
end
local function produce(i)
 capture=nil
 udg_spawned_unit[1]=T.unit(1,T.str(udg_spawn_unit[i]))
 BalanceFinishWave(i,1,1)
 GroupRemoveUnit(AXArmy[1],udg_spawned_unit[1])
 RemoveUnit(udg_spawned_unit[1])
 return capture
end
for _,level in ipairs({0,1,3}) do
 for _,id in ipairs({"Rhme","Rhar","Rhan","Robs","R004"}) do
  SetPlayerTechResearched(Player(0),FourCC(id),level)
 end
 for alt=26,50 do
  local i=1
  while i<=25 and udg_spawn_unit[i]~=udg_spawn_unit[alt] do i=i+1 end
  T.check("switch "..alt.." vs "..i.." tech "..level,function()
   T.ok(i<=25,"standard counterpart")
   T.eq(SyncTicks[alt],SyncTicks[i],"interval")
   local a=produce(i)
   local b=produce(alt)
   for _,field in ipairs({"id","range","hp","cd","damage","dice","armor","defense","level"}) do
    T.ok(a[field]~=nil,field.." set")
    T.eq(b[field],a[field],field)
   end
   if i==3 then T.eq(b.range,655+(level>0 and 100+55*(level-1) or 0),"Archer range upgrade") end
   if i==9 or i==18 or i==20 then T.eq(b.defense,1,"medium armor") end
  end)
 end
end