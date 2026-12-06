from pathlib import Path
import sys,struct,json,hashlib
r=Path(__file__).resolve().parents[1];sys.path.insert(0,str(r/'build/league-free-items/tools/ff'))
from lookup import _decrypt, hash_string, DELETED,EMPTY
w=r/'build/local-rc6-pooling-final';old=next((w/'projects/799x/release').glob('*.w3x'));new=next((w/'build/799x').glob('*.w3x'))
def blocks(p):
    d=p.read_bytes();i=d.index(b'MPQ\x1a');_,_,_,v,_,ht,bt,nh,nb=struct.unpack_from('<4sIIHHIIII',d,i);assert v==0
    def table(pos,n,key):
        a=_decrypt(d[i+pos:i+pos+n*16],hash_string(key,3));return [tuple(a[j:j+4]) for j in range(0,len(a),4)]
    hs=table(ht,nh,'(hash table)');bs=table(bt,nb,'(block table)');out={}
    for a,b,l,k in hs:
        if k in (EMPTY,DELETED):continue
        off,c,n,flags=bs[k];key=(a,b,l);assert key not in out;out[key]=(n,flags,hashlib.sha256(d[i+off:i+off+c]).digest())
    return out
a,b=blocks(old),blocks(new);assert a.keys()==b.keys()
allowed={ (hash_string(x,1),hash_string(x,2)):x for x in ('war3map.j','war3map.wct','war3map.wtg','war3map.w3i','(listfile)','(attributes)') }
changed=[k for k in a if a[k]!=b[k]];assert all(k[:2] in allowed for k in changed),changed
result=dict(entries=len(a),unchanged=len(a)-len(changed),changed=[allowed[k[:2]] for k in changed],sha256=hashlib.sha256(new.read_bytes()).hexdigest())
print(result);(w/'archive-verification.json').write_text(json.dumps(result,indent=2))
