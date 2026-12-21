"""Checks the two representations of all eight shop rows and their approach lanes."""
import math
import re
import struct
from collections import deque

class Reader:
    def __init__(self,b):self.b=b;self.o=0
    def get(self,f):
        v=struct.unpack_from('<'+f,self.b,self.o);self.o+=struct.calcsize('<'+f)
        return v[0] if len(v)==1 else v
    def skip(self,n):self.o+=n
def placements(b):
    r=Reader(b);r.o=12;count=r.get('I');out=[]
    for _ in range(count):
        start=r.o; kind=r.get('4s').decode();r.skip(4);x,y,z=r.get('fff');angle=r.get('f')
        r.skip(12+4+4+1);owner=r.get('I');r.skip(2+12)
        for _ in range(r.get('I')):r.skip(r.get('I')*8)
        r.skip(24);r.skip(r.get('I')*8);r.skip(r.get('I')*12);random=r.get('I')
        if random==0:r.skip(4)
        elif random==1:r.skip(8)
        elif random==2:r.skip(r.get('I')*8)
        else:raise AssertionError(random)
        r.skip(8);ident=r.get('I');r.skip(12)
        out.append(dict(kind=kind,x=x,y=y,angle=angle,owner=owner,id=ident,start=start,end=r.o))
    assert r.o==len(b),(r.o,len(b))
    return out

def verify_shops(read,tables,j):
    units=tables['.w3u']
    items=tables['.w3t']
    order='nFHT n012 n007 n00R n01T n01Y n02N n045 n046 n003'.split()
    owners=[3,4,1,0,9,11,6,7]
    places=placements(read('war3mapUnits.doo'))
    script=j.split('function CreateAllUnits takes',1)[1].split('endfunction',1)[0]
    assert script.count("call AddItemToStock(u,'IGs1',1,1)")==8
    assert not re.search(r'call InitTrig_(kill_blink_shop|block_from_shop)_t',j)
    runtime={}
    for p,c,x,y in re.findall(r"WithSkin\(Player\((\d+)\), '(....)', ([^,]+), ([^,]+),",script):
        if c in order or c=='necr':
            x,y=float(x),float(y)
            key=round(math.atan2(y+256,x)*4/math.pi)%8,c
            assert key not in runtime
            runtime[key]=(int(p),x,y)
    assert len(runtime)==80
    for d in places:
        c,x,y=d['kind'],d['x'],d['y']
        if c not in order and c!='necr':continue
        k=round(math.atan2(y+256,x)*4/math.pi)%8
        p,sx,sy=runtime.pop((k,c))
        assert p==d['owner']==(owners[k] if c in ['n003','necr'] else 27)
        assert math.dist((x,y),(sx,sy))<.01
    assert not runtime
    # Flood the actual pathing grid with a margin for a walking hero.
    wpm=read('war3map.wpm')
    w,h=struct.unpack_from('<II',wpm,8)
    ox,oy=struct.unpack_from('<ff',read('war3map.w3e'),77)
    def cell(x,y):return int((x-ox)//32),int((y-oy)//32)
    blocked={(i%w,i//w) for i,v in enumerate(wpm[16:]) if v&2}
    counters=[]
    for d in places:
        if d['kind'] not in order+['hwtw','n000','n004','n01B','sloc']:continue
        x,y=d['x'],d['y']
        if d['kind'] in order:
            k=round(math.atan2(y+256,x)*4/math.pi)%8
            a=k*math.pi/4
            lateral=(order.index(d['kind'])-4.5)*200
            assert math.dist((x,y),(4320*math.cos(a)-lateral*math.sin(a),-256+4320*math.sin(a)+lateral*math.cos(a)))<.01
            counters.append((d['kind'],x,y,a))
        # Conservatively reserve a footprint even for a shop with no pathing texture.
        size=192 if d['kind']=='sloc' else 72
        i,l=cell(x,y)
        for ix in range(i-6,i+7):
            for iy in range(l-6,l+7):
                if max(abs(ox+32*ix+16-x),abs(oy+32*iy+16-y))<=size:blocked.add((ix,iy))
    assert len(counters)==72
    for k,p in enumerate(owners):
        x,y=[float(re.search(r'set SF_Tavern'+axis+r'\['+str(p+1)+r'\]=([\d.-]+)',j)[1])for axis in 'XY']
        a=k*math.pi/4
        assert math.dist((x,y),(4320*math.cos(a)+900*math.sin(a),-256+4320*math.sin(a)-900*math.cos(a)))<.01
        counters.append(('nFHT',x,y,a))
    closed={(i+di,l+dl) for i,l in blocked for di in (-1,0,1) for dl in (-1,0,1)}
    start=cell(320,-256)
    assert start not in closed
    reached={start}
    q=deque([start])
    while q:
        i,l=q.popleft()
        for pt in ((i-1,l),(i+1,l),(i,l-1),(i,l+1)):
            if 0<=pt[0]<w and 0<=pt[1]<h and pt not in reached and pt not in closed:
                reached.add(pt)
                q.append(pt)
    for c,x,y,a in counters:
        assert max(abs(x),abs(y+256))<=4352
        assert any(cell(x-d*math.cos(a),y-d*math.sin(a)) in reached for d in range(160,353,16)),(c,x,y)
    for c in ['A021','A0DV']:
        ab=tables['.w3a'][c]
        assert ab['Neu1.1']==ab['aran.1']==450
    def check_card(shop,codes):
        slots=set()
        for code in codes:
            item=code in items
            ext='w3t' if item else 'w3u'
            obj={**tables['.'+ext].get(code,{}),**tables['Skin.'+ext].get(code,{})}
            slot=4*obj['ubpy']+obj['ubpx']
            assert slot not in slots and 0<=slot<12 and obj['uhot']=='QWERASDFZXCV'[slot],(shop,code,slot)
            slots.add(slot)
    for c in order[1:-1]:
        assert any(i in units[c]['uabi'].split(',') for i in ('A021','A0DV'))
        goods=units[c].get('usei','').split(',')+units[c].get('useu','').split(',')
        if c=='n007':goods.append('IGs1')
        assert 'I001' not in goods
        check_card(c,[g for g in goods if g])
    catalog=re.findall(r"call F9_StockEntry\(shop,'(....)',(\d),(\d+),(\d+)\)",j)
    assert len(set(r[0] for r in catalog))==len(catalog)==38
    for c,page,start,refill in catalog:
        row=items[c] if c in items else units[c]
        delay,interval=('isst','istr') if c in items else ('usst','usrg')
        assert row.get(delay,0)==int(start) and row[interval]==int(refill)>0
    for kind,sizes in [('n00R',[10,10,1]),('n01Y',[10,7])]:
        for page,n in enumerate(sizes):
            codes=[c for c,p,*_ in catalog if (c in items)==(kind=='n01Y') and int(p)==page]
            assert len(codes)==n
            check_card(kind,codes)
    assert units['nws1']['ulba']==units['nws1']['ugol']==450
    print('PASS eight matching runtime/editor rows, 80 accessible counters, shop cards, 21 hires, 17 recipes and refill times')
