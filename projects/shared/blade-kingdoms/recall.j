function SKHome takes integer pn, boolean recall returns nothing
    local group g=CreateGroup()
    local unit u
    local real x=SKBaseX[pn]
    local real y=SKBaseY[pn]
    local real a=0.
    local integer count=0
    if recall then
        call GroupEnumUnitsOfPlayer(g,Player(pn-1),null)
    else
        call GroupEnumUnitsInRange(g,x,y,245.,null)
    endif
    loop
        set u=FirstOfGroup(g)
        exitwhen u==null
        call GroupRemoveUnit(g,u)
        if GetWidgetLife(u)>0.405 and not IsUnitType(u,UNIT_TYPE_STRUCTURE) and GetUnitAbilityLevel(u,'Aloc')==0 and not IsUnitHidden(u) then
            set a=a+2.39996
            call IssueImmediateOrder(u,"stop")
            call SetUnitPosition(u,x+(310.+I2R(ModuloInteger(count,4))*55.)*Cos(a),y+(310.+I2R(ModuloInteger(count,4))*55.)*Sin(a))
            set count=count+1
        endif
    endloop
    call DestroyGroup(g)
    set g=null
endfunction
