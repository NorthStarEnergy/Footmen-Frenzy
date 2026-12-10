function NS_Name takes integer id returns string
    if id == 0 then
        return "Maya Chen II"
    elseif id == 1 then
        return "Elise Park"
    elseif id == 2 then
        return "Alex Morgan"
    elseif id == 3 then
        return "Miles Bennett"
    endif
    return "Ethan Cole"
endfunction

// NorthStar's preflop hand score, expressed in percentage points.
function NS_Preflop takes integer first, integer second returns integer
    local integer a = ModuloInteger(first,13)+2
    local integer b = ModuloInteger(second,13)+2
    local integer value = (a+b-10)*100/24
    if a == b then
        return 48+(a-2)*43/10
    endif
    if first/13 == second/13 then
        set value = value+7
    endif
    if IAbsBJ(a-b) == 1 then
        set value = value+4
    endif
    if a == 14 or b == 14 then
        set value = value+4
    endif
    return IMinBJ(96,value)
endfunction

// Group visible hands using the same features as sample_equity.py.
function NS_Postflop takes integer p, integer n returns integer
    local integer base = p*9
    local integer first = PK_Cards[base+2]
    local integer second = PK_Cards[base+3]
    local integer a = ModuloInteger(first,13)+2
    local integer b = ModuloInteger(second,13)+2
    local integer top = 0
    local integer matched = 0
    local integer pairGroup = 0
    local integer suitA = 1
    local integer suitB = 1
    local integer i = 1
    local integer j
    local integer card
    local integer r
    local integer boardIn
    local integer allInWindow
    local integer draw = 0
    local integer high = 0
    local integer score = PK_Score(p,1,n)
    loop
        exitwhen i > 14
        set NS_BoardRank[i] = false
        set i = i+1
    endloop
    if first/13 == second/13 then
        set suitA = 2
        set suitB = 2
    endif
    set i = 0
    loop
        exitwhen i >= n
        set card = PK_Cards[base+4+i]
        set r = ModuloInteger(card,13)+2
        set top = IMaxBJ(top,r)
        set NS_BoardRank[r] = true
        if card/13 == first/13 then
            set suitA = suitA+1
        endif
        if card/13 == second/13 then
            set suitB = suitB+1
        endif
        set i = i+1
    endloop
    if a == b or NS_BoardRank[a] then
        set matched = a
    endif
    if NS_BoardRank[b] then
        set matched = IMaxBJ(matched,b)
    endif
    if matched >= top then
        set pairGroup = 2
    elseif matched > 0 then
        set pairGroup = 1
    endif
    if n == 5 then
        if score == PK_Score5(PK_Cards[base+4],PK_Cards[base+5],PK_Cards[base+6],PK_Cards[base+7],PK_Cards[base+8]) then
            set pairGroup = 3
        endif
    elseif suitA == 4 or suitB == 4 then
        set draw = 1
    else
        set i = 1
        loop
            exitwhen i > 10 or draw == 1
            set j = i
            set boardIn = 0
            set allInWindow = 0
            loop
                exitwhen j >= i+5
                set r = j
                if j == 1 then
                    set r = 14
                endif
                if NS_BoardRank[r] then
                    set boardIn = boardIn+1
                    set allInWindow = allInWindow+1
                elseif a == r or b == r then
                    set allInWindow = allInWindow+1
                endif
                set j = j+1
            endloop
            if allInWindow == 4 and boardIn < 4 then
                set draw = 1
            endif
            set i = i+1
        endloop
    endif
    if IMaxBJ(a,b) >= 12 then
        set high = 1
    endif
    return NS_Equity(n,(score/759375)*16+pairGroup*4+draw*2+high)
endfunction

// Returns fold, check/call, or raise. The table checks raise legality and sizing.
function NS_Move takes integer p, integer due, integer pot, integer blind, integer roll returns integer
    local integer id = NS_Dealt[p]
    local integer n = PK_BoardCount(p)
    local integer price = 100*due/IMaxBJ(1,pot+due)
    local integer value
    local integer pressure
    local integer defend
    local integer caution = 0
    local integer first = PK_Cards[p*9+2]
    local integer second = PK_Cards[p*9+3]
    if n == 0 then
        set value = NS_Preflop(first,second)
        if PK_Dealer[p] == 1 then
            set value = value+5
        endif
        set pressure = IMinBJ(88,IMaxBJ(0,(value-25)*2))
        set defend = 19+price/2
        if due > blind then
            set pressure = IMaxBJ(0,value-53)
            set defend = 25+price/2+IMinBJ(28,2*due/blind)
        endif
    else
        set value = NS_Postflop(p,n)
        set defend = price+6
        // A large bet represents a stronger range than a random pair of cards.
        if due > 0 then
            set defend = defend+price/3
        endif
        set pressure = IMinBJ(91,IMaxBJ(3,(value-39)*2))
        if due > 0 then
            set pressure = IMaxBJ(2,(value-56)*2)
        endif
    endif
    if id == 0 then
        // Maya flats more, including with some hands strong enough to reraise.
        set pressure = pressure-9
        set defend = defend-3
    elseif id == 1 then
        // Elise gives up marginal bluff catchers, particularly on the river.
        set caution = 3
        if n == 5 then
            set caution = 9
        endif
        set defend = defend+caution
    elseif id == 2 then
        // Alex pushes early edges and removes some speculative river bluffs.
        if n < 4 then
            set pressure = pressure+8
        elseif n == 5 and value < 50 then
            set pressure = 0
        endif
    elseif id == 3 then
        // Miles checks some big hands and rarely fires an empty bluff.
        if value >= 65 then
            set pressure = pressure-16
        elseif value < 45 then
            set pressure = 1
        endif
        set defend = defend-2
    else
        // Ethan's easier heads-up adaptation opens wide and overdefends small bets.
        if n == 0 then
            set pressure = pressure+17
            set defend = defend-13
        elseif price <= 28 then
            set defend = defend-10
        endif
    endif
    if due > 0 and value < defend and roll >= IMaxBJ(0,18-3*(defend-value)) then
        return 0
    endif
    if roll < pressure then
        return 2
    endif
    return 1
endfunction
