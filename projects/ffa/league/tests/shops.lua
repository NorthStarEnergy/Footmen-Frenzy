T.lobby({[1]={name="Alpha",team=0},[2]={name="Bravo",team=4},[4]={name="Delta",team=5},[5]={name="Echo",team=1},[7]={name="Foxtrot",team=6},[8]={name="Golf",team=2},[10]={name="Hotel",team=7},[12]={name="India",team=3}})
T.boot()
T.advance(2)

local seats={1,2,4,5,7,8,10,12}
local shops,heroes={},{}
local function has(shop,code)
 local s=shop.stock and shop.stock[FourCC(code)]
 return s~=nil and s.current>0
end
local function flip(pn,shop,code)
 T.ok(has(shop,code),"page control "..pn)
 T.buyUnit(heroes[pn],shop,code)
 T.advance(.02)
 T.ok(has(shop,code),"page control restored "..pn)
end
for _,pn in ipairs(seats) do
 shops[pn]={}
 heroes[pn]=T.unit(pn,"H043",SF_BaseX[pn],SF_BaseY[pn])
 T.check("base "..pn.." has its own shops and no four-team traps",function()
  T.eq(#T.unitsOf(pn,"n003"),1,"upgrade shop")
  T.eq(#T.unitsOf(pn,"hwtw"),2,"towers")
  for _,code in ipairs({"n012","n007","n00R","n01T","n01Y","n02N","n045","n046"}) do
   local count=0
   for _,shop in ipairs(T.unitsOf(28,code)) do
    local dist=(shop.x-SF_BaseX[pn])^2+(shop.y-SF_BaseY[pn])^2
    if dist<1000^2 then count=count+1 shops[pn][code]=shop end
   end
   T.eq(count,1,code)
  end
  T.ok(has(shops[pn].n007,"IGs1"),"global stock")
  T.ok(gg_trg_block_from_shop_t1==nil and gg_trg_block_from_shop_t4==nil and gg_trg_kill_blink_shop_t1==nil and gg_trg_kill_blink_shop_t4==nil,"old traps")
 end)
end
for _,pn in ipairs(seats) do
 T.check("base "..pn.." opening and page cycle",function()
  local c,r=shops[pn].n00R,shops[pn].n01Y
  T.ok(has(c,"hrdh") and not has(c,"uobs"),"horse available and statue locked")
  T.ok(has(r,"I02O") and not has(r,"I00B"),"opening recipes")
  flip(pn,c,"h02U")
  T.ok(has(c,"n052") and not has(c,"hrdh"),"creep 2")
  flip(pn,c,"h02U")
  T.ok(not has(c,"n03M") and not has(c,"n052"),"hydra locked")
  flip(pn,c,"h02U")
  T.ok(has(c,"hrdh") and not has(c,"uobs"),"creep wrap")
  flip(pn,r,"h037")
  T.ok(has(r,"I03Z") and not has(r,"I02O"),"recipe 2")
  flip(pn,r,"h037")
  T.ok(has(r,"I02O") and not has(r,"I03Z"),"recipe wrap")
 end)
end
T.check("creep restock cannot be reset by paging",function()
 local c=shops[1].n00R
 T.ok(has(c,"h000"),"worker")
 T.buyUnit(heroes[1],c,"h000")
 for i=1,3 do flip(1,c,"h02U") end
 T.ok(not has(c,"h000"),"worker sold")
 T.ok(has(shops[2].n00R,"h000"),"other base worker")
 T.advance(3.05)
 T.ok(has(c,"h000"),"worker replenished")
end)
T.check("one global silence across all eight shops",function()
 T.buyItem(heroes[2],shops[2].n007,"IGs1")
 T.ok(GSI_Purchased,"purchased")
 for _,pn in ipairs(seats) do T.ok(not has(shops[pn].n007,"IGs1"),"cleared "..pn) end
end)
T.advance(6)
T.check("recipe restock survives page switch and does not leak to other bases",function()
 local r=shops[1].n01Y
 T.ok(has(r,"I00Z"),"10 second recipe opened")
 T.buyItem(heroes[1],r,"I00Z")
 flip(1,r,"h037")
 flip(1,r,"h037")
 T.ok(not has(r,"I00Z"),"spent")
 T.ok(has(shops[2].n01Y,"I00Z"),"neighbor stock")
 flip(1,r,"h037")
 T.advance(10.05)
 T.ok(not has(r,"I00Z"),"hidden during refill")
 flip(1,r,"h037")
 T.ok(has(r,"I00Z"),"ready again")
end)
T.advance(585)
for _,pn in ipairs(seats) do
 T.check("base "..pn.." full catalog after tech unlock",function()
  local c,r=shops[pn].n00R,shops[pn].n01Y
  local seen={}
  local function checkPage(shop,count,button)
   local stock=T.stock(shop)
   T.eq(#stock,count+1,"purchases and button")
   for _,id in ipairs(stock) do
    if id~=button then T.ok(not seen[id],id.." duplicate") seen[id]=true end
   end
   flip(pn,shop,button)
  end
  checkPage(r,10,"h037")
  checkPage(r,7,"h037")
  checkPage(c,10,"h02U")
  checkPage(c,10,"h02U")
  T.ok(has(c,"n03M"),"hydra")
  checkPage(c,1,"h02U")
  T.ok(has(c,"uobs") and seen.nws1,"430s statue, 540s summon")
 end)
end
