T.lobby()
T.boot()
local h=T.unit(1,"E00Z",20,30)
UnitAddAbility(h,FourCC('AkSv'))
SetUnitAbilityLevel(h,FourCC('AkSv'),3)
local old=IssuePointOrder
local count,x,y,source=0
IssuePointOrder=function(u,order,a,b)
 if order=="silence" then count=count+1 x=a y=b source=u return true end
 return old(u,order,a,b)
end
T.cast(h,"AkSv")
T.check("Veil starts at Akama",function() T.eq(count,1,"pulse") T.eq(x,20,"x") T.eq(y,30,"y") end)
SetUnitX(h,310)
SetUnitY(h,240)
T.advance(0.25)
T.check("Veil follows caster",function() T.eq(count,2,"second pulse") T.eq(x,310,"x") T.eq(y,240,"y") end)
T.advance(15)
T.check("Veil stops at 15 seconds",function() T.eq(count,75,"pulses") T.ok(source.removed,"removed") end)
T.cast(h,"AkSv")
T.kill(h,T.unit(4,"hfoo"))
T.advance(0.3)
T.check("Veil stops on death",function() T.eq(count,76,"pulse stopped") T.ok(source.removed,"removed") end)
