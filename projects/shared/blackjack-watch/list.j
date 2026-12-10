function BJWatchList takes integer s returns nothing
    local integer host = 1
    local integer count = 0
    local integer index = 0
    local integer row
    local integer key
    local integer pages
    local integer hand
    local boolean show
    local framehandle eye
    local string name
    loop
        exitwhen host > 24
        if host != s and BJWatchActive(host) then
            set count = count+1
        endif
        set host = host+1
    endloop
    set pages = IMaxBJ(1,(count+3)/4)
    set BJWatchPage[s] = ModuloInteger(BJWatchPage[s],pages)
    set host = 1
    loop
        exitwhen host > 24
        set key = s*25+host
        set eye = BJWatchEye[key]
        if eye != null then
            set show = false
            if BJWatchActive(host) then
                set show = CAS_view[s] == 1 and index/4 == BJWatchPage[s]
                if show then
                    set row = ModuloInteger(index,4)
                    set hand = BJ_seat[host]*2
                    set name = CAS_Name(host)
                    if StringLength(name) > 14 then
                        set name = SubString(name,0,14)+"..."
                    endif
                    call BlzFrameSetText(CAS_row[s*6+row],name+"|n"+CUI_Value(I2S(BJ_bet[hand]+BJ_bet[hand+1])+"g"))
                    call BlzFrameSetVisible(CAS_row[s*6+row],true)
                    call BlzFrameSetPoint(eye,FRAMEPOINT_TOPLEFT,CAS_root[s],FRAMEPOINT_TOPLEFT,0.159,-0.174-0.039*I2R(row))
                endif
                set index = index+1
            endif
            call BlzFrameSetVisible(eye,show)
        endif
        set host = host+1
    endloop
    call BlzFrameSetVisible(CAS_button[s*64+16],CAS_view[s] == 1 and pages > 1)
    call CUI_Text(CAS_button[s*64+16],"Games "+I2S(BJWatchPage[s]+1)+"/"+I2S(pages)+" >")
    call BlzFrameSetVisible(CAS_button[s*64+61],CAS_view[s] == 1 and BJWatchHost[s] > 0)
    if CAS_view[s] == 1 then
        call BlzFrameSetText(CAS_content[s*32],"LIVE GAMES  "+I2S(count))
        call BlzFrameSetVisible(CAS_content[s*32],true)
        if count == 0 then
            call BlzFrameSetText(CAS_row[s*6],"No other games")
            call BlzFrameSetVisible(CAS_row[s*6],true)
        endif
    endif
    set eye = null
endfunction
