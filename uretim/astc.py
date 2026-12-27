import numpy as np, struct, sys, time, glob, os
from PIL import Image
import astc_encoder as A
from concurrent.futures import ThreadPoolExecutor
V='/home/claude/oyun/varlik/'
def enc(a,b=5,q=60.0):
    h,w=a.shape[:2]; cfg=A.ASTCConfig(A.ASTCProfile.LDR,b,b,1,q); ctx=A.ASTCContext(cfg); im=A.ASTCImage(A.ASTCType.U8,w,h,1,a.tobytes()); sw=A.ASTCSwizzle.from_str("RGBA"); d=ctx.compress(im,sw); n=((w+b-1)//b)*((h+b-1)//b)*16; assert len(d)==n,(len(d),n); return bytes(d)
def mips(a,alfa_kesim=False):
    L=[a]; im=a.astype(np.float32)
    while max(im.shape[:2])>1:
        h,w=im.shape[:2]; im=im[:h//2*2 or 1,:w//2*2 or 1]
        nh,nw=max(1,h//2),max(1,w//2); r=im
        r=(r[0::2]+r[1::2])/2 if h>1 else r; r=(r[:,0::2]+r[:,1::2])/2 if w>1 else r; im=r[:nh,:nw]; L.append(np.ascontiguousarray(np.clip(im+.5,0,255).astype(np.uint8)))
    return L
def yaz(ad,kat,b,q):
    t=time.time(); ms=[mips(k) for k in kat]; n=len(ms[0]); jobs=[(m,l) for m in range(n) for l in range(len(kat))]
    with ThreadPoolExecutor(4) as ex: R=list(ex.map(lambda j:enc(ms[j[1]][j[0]],b,q),jobs))
    h,w=kat[0].shape[:2]; f=open(V+ad,'wb'); f.write(struct.pack('<6I',0x3143544E,w,h,len(kat),n,b)); f.write(b''.join(R)); f.close(); print(ad,w,h,len(kat),n,os.path.getsize(V+ad)//1024,'KB',round(time.time()-t,1),'sn',flush=True)
if 'sehir' in sys.argv:
    z=np.load('/home/claude/dl/out/kat.npz'); yaz('sehir.astc',[np.ascontiguousarray(np.dstack([z['c'][i],z['m'][i]])) for i in range(32)],5,40.0)
if 'insan' in sys.argv:
    for f in sorted(glob.glob(V+'*.webp')):
        k=os.path.basename(f)[:-5]
        if k.startswith(('arac','golge.','simge','ar_','gok','yaprak')) : continue
        a=np.array(Image.open(f).convert('RGBA')); yaz(k+'.astc',[np.ascontiguousarray(a)],6 if k in('yaprak','gok','vitrin') or k[0]=='s' and len(k)==2 else 5,40.0)
if 'araba' in sys.argv:
    for f in sorted(glob.glob(V+'ar_*k.webp')):
        k=os.path.basename(f)[:-5]; yaz(k+'.astc',[np.ascontiguousarray(np.array(Image.open(f).convert('RGBA')))],5,40.0)

if 'gok' in sys.argv: yaz('gok.astc',[np.load('/home/claude/dl/out/gok.npy')],6,40.0)

if 'yaprak' in sys.argv: yaz('yaprak.astc',[np.ascontiguousarray(np.array(Image.open(V+'yaprak.webp').convert('RGBA')))],6,40.0)

for q in sys.argv:
    if q.startswith('ar_'): yaz(q+'.astc',[np.ascontiguousarray(np.array(Image.open(V+q+'.webp').convert('RGBA')))],5,40.0)

if 'vitrin' in sys.argv: yaz('vitrin.astc',[np.ascontiguousarray(np.array(Image.open(V+'vitrin.webp').convert('RGBA')))],6,40.0)
