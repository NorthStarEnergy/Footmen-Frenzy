
T.lobby({[1]={name="Alpha",team=0},[2]={name="Bravo",team=0},[4]={name="Delta",team=5}})
T.boot()
SetPlayerAlliance(Player(0), Player(1), ALLIANCE_PASSIVE, true)
SetPlayerAlliance(Player(1), Player(0), ALLIANCE_PASSIVE, true)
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
