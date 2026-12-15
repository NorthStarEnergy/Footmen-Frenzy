function Trig_Set_Exp_Bonus_Rate_Upon_Leveling_Func002Func002A takes nothing returns nothing
    local player p=GetEnumPlayer()
    local integer pn=GetConvertedPlayerId(p)
    local unit hero=udg_herO[pn]
    if udg_maphack[pn] then
        call SetPlayerHandicapXPBJ(p,25.00)
    elseif udg_Exp_Level_Was_Reached[4] and (hero==null or GetHeroLevel(hero)<4) then
        call SetPlayerHandicapXPBJ(p,200.00)
    else
        call SetPlayerHandicapXPBJ(p,100.00)
    endif
    set hero=null
    set p=null
endfunction

function Trig_Set_Exp_Bonus_Rate_Upon_Leveling_Actions takes nothing returns nothing
    local unit hero=GetTriggerUnit()
    local integer pn=GetConvertedPlayerId(GetOwningPlayer(hero))
    if hero==udg_herO[pn] and not IsUnitIllusion(hero) then
        if GetHeroLevel(hero)>=4 then
            set udg_Exp_Level_Was_Reached[4]=true
        endif
        call ForForce(GetPlayersAll(),function Trig_Set_Exp_Bonus_Rate_Upon_Leveling_Func002Func002A)
    endif
    set hero=null
endfunction
