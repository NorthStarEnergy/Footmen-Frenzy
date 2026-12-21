T.lobby({[1]={name="Alpha",team=0},[2]={name="Bravo",team=4},[4]={name="Delta",team=5},[5]={name="Echo",team=1},[7]={name="Foxtrot",team=6},[8]={name="Golf",team=2},[10]={name="Hotel",team=7},[12]={name="India",team=3}})
T.boot()
T.advance(2)

local seats={1,2,4,5,7,8,10,12}
T.check("King startup and eight independent bases",function()
 T.ok(SKEnabled and SKReady,"King initialized")
 for _,pn in ipairs(seats)do
  T.ok(udg_player_active[pn],"active "..pn)
  T.eq(SKKing[pn],pn,"independent "..pn)
  T.ok(udg_base[pn]~=nil,"base "..pn)
 end
end)
T.check("Part 2 and hero stat tables",function()
 T.eq(udg_total_hero_count,92,"roster")
 for slot,code in pairs({[34]="N01D",[71]="O00X",[51]="HGr1",[72]="H043",[77]="E00Z",[88]="H04Y",[92]="HOr1"})do
  T.eq(udg_hero_type[slot],FourCC(code),code)
 end
 T.eq(udg_hero_STR_base[34],17,"Firelord")
 T.eq(udg_hero_AGI_base[34],21,"Firelord")
 T.eq(udg_hero_INT_base[34],16,"Firelord")
 T.eq(udg_hero_STR_base[71],19,"Shere-Khan")
 T.eq(udg_hero_AGI_base[71],19,"Shere-Khan")
 T.eq(udg_hero_INT_base[71],16,"Shere-Khan")
end)
T.check("starting economy and tech timers",function()
 T.eq(udg_startgold,100,"configured gold")
 for _,pn in ipairs(seats) do T.eq(T.gold(pn),100,"opening gold "..pn) end
 T.eq(udg_colossal_max_wave,10,"cap")
 for _,row in ipairs({{udg_timer_tech_delay_t1,210},{udg_timer_tech_delay_t2,480},{udg_timer_unit_ugrades,630}}) do
  local left=TimerGetRemaining(row[1])
  T.ok(left>row[2]-3 and left<=row[2],"remaining "..left.." for "..row[2])
 end
end)
T.check("claim, stale offer, random replacement and mirror exception",function()
 udg_selected_mode=3
 DraftAllPick=false
 SF_Picked[2]=true
 udg_herO[2]=T.unit(2,"H043")
 SF_PoolCount[1]=2
 SF_Pool[129]=FourCC("H043")
 SF_Pool[130]=FourCC("HOr1")
 T.ok(not F8_OfferFree(FourCC("H043")),"stale offer blocked")
 T.eq(F8_DrawFree(1),FourCC("HOr1"),"unclaimed only")
 SF_PoolCount[1]=1
 T.eq(F8_DrawFree(1),0,"exhausted pool")
 udg_mode_mirror=true
 T.ok(F8_OfferFree(FourCC("H043")),"mirror")
 udg_mode_mirror=false
end)
T.check("neutral timers and four hill stages",function()
 Trig_KOTH_Setup_Actions()
 T.eq(TimerGetRemaining(udg_KOTH_Second_Hill_Timer),900,"2")
 T.eq(TimerGetRemaining(udg_KOTH_Third_Hill_Timer),1800,"3")
 T.eq(TimerGetRemaining(udg_KOTH_Fourth_Hill_Timer),2700,"4")
 for _,fn in ipairs({Trig_KOTH_Second_Hill_Actions,Trig_KOTH_Third_Hill_Actions,Trig_KOTH_Fourth_Hill_Actions}) do
  udg_KOTH_Player=Player(0)
  udg_KOTH_Team_Number=S8Team(1)
  fn()
  local gold=T.gold(1)
  local left=udg_KOTH_Gold_Remaining
  Trig_KOTH_Income_Actions()
  T.eq(udg_KOTH_Player,Player(PLAYER_NEUTRAL_PASSIVE),"neutral")
  T.eq(T.gold(1),gold,"no former income")
  T.eq(udg_KOTH_Gold_Remaining,left,"no hill balance lost")
 end
end)
T.check("King gets capture once and keeps hold progress",function()
 SKKing[2]=1
 local killer=T.unit(2,"hfoo")
 GetKillingUnitBJ=function()return killer end
 udg_KOTH_Player=Player(PLAYER_NEUTRAL_PASSIVE)
 local old=T.gold(1)
 Trig_KOTH_Hill_Dies_Actions()
 T.eq(udg_KOTH_Player,Player(0),"King owns the hill")
 T.eq(T.gold(1)-old,udg_KOTH_Gold_Bounty,"bonus")
 udg_KOTH_Team_Gold_Earned_Reset[S8Team(1)]=81
 old=T.gold(1)
 Trig_KOTH_Hill_Dies_Actions()
 T.eq(T.gold(1),old,"same side")
 T.eq(udg_KOTH_Team_Gold_Earned_Reset[S8Team(1)],81,"progress")
 Trig_KOTH_Income_Actions()
 T.eq(T.gold(1)-old,udg_KOTH_Gold_Rewarded,"income")
end)
