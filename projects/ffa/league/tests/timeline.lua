T.lobby({[1]={name="Alpha",team=0},[2]={name="Bravo",team=4},[4]={name="Delta",team=5},[5]={name="Echo",team=1},[7]={name="Foxtrot",team=6},[8]={name="Golf",team=2},[10]={name="Hotel",team=7},[12]={name="India",team=3}})
T.boot()
T.advance(2)

local seats={1,2,4,5,7,8,10,12}
for _,r in ipairs({{"R00D",210,udg_timer_tech_delay_t1},{"R00G",480,udg_timer_tech_delay_t2},{"R00E",630,udg_timer_unit_ugrades}}) do
 local left=TimerGetRemaining(r[3])
 T.advance(left-0.1)
 T.check(r[1].." locked before "..r[2],function()
  for _,pn in ipairs(seats) do T.eq(GetPlayerTechCountSimple(FourCC(r[1]),Player(pn-1)),0,"locked "..pn) end
 end)
 T.advance(0.2)
 T.check(r[1].." unlocked after "..r[2],function()
  for _,pn in ipairs(seats) do T.eq(GetPlayerTechCountSimple(FourCC(r[1]),Player(pn-1)),1,"open "..pn) end
 end)
end
