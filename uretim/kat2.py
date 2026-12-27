# Blender'da pişen cepheleri doku dizisine yerleştir
import numpy as np,cv2,os
from PIL import Image
z=np.load('out/kat.npz') if not os.path.exists('out/kat0.npz') else np.load('out/kat0.npz')
if not os.path.exists('out/kat0.npz'): np.savez('out/kat0.npz',c=z['c'],m=z['m'])
c,m=z['c'].copy(),z['m'].copy(); O=512
def gor(a): return cv2.resize(a,(O,O),interpolation=cv2.INTER_AREA)
for k,kz in ((8,4.9),(9,4.2),(12,5.2),(13,5.0),(14,4.2),(15,5.2),(17,5.4),(18,4.6),(19,4.8),(22,4.4),(20,1.35)):
    p=f'cep/k{k}.png'
    if not os.path.exists(p) or not os.path.exists(p[:-4]+'_m.png'): print('yok',k); continue
    a=cv2.imread(p,-1)[...,:3].astype(np.float32)[...,::-1]/65535*kz; a=gor(a); a=a/(1+np.maximum(a-.75,0)*.6); s=np.sqrt(np.clip(a,0,1)); k5=cv2.GaussianBlur(s,(0,0),.8); s=np.clip(s+(s-k5)*.55,0,1)
    mk=gor(np.clip(cv2.imread(p[:-4]+'_m.png',-1)[...,0].astype(np.float32)/65535,0,1)); l=s.mean(2); mk=mk*np.where(l>.45,.72,.95)
    if k in(18,22): pass
    c[k]=(s*255+.5).astype(np.uint8); m[k]=(mk*255+.5).astype(np.uint8); print(k,round(float(s[2:14,10:30].mean()),2),round(float(z['c'][k][2:14,10:30].mean()/255),2))
d=cv2.resize(cv2.imread('cep/duz.png'),(O,O),interpolation=cv2.INTER_AREA)[...,::-1]; c[6]=d; m[6]=0
# kilit taşı: yeşile kaçmasın
g=c[7].astype(np.float32); l=g.mean(2,keepdims=True); c[7]=np.clip((l+(g-l)*.35)*np.array([1.03,1.0,.95])*1.08,0,255).astype(np.uint8)
np.savez('out/kat.npz',c=c,m=m)
sh=np.vstack([np.hstack(c[i*8:i*8+8]) for i in range(4)]); mh=np.vstack([np.hstack(m[i*8:i*8+8]) for i in range(4)]); V='../oyun/varlik/'
Image.fromarray(sh).save(V+'sehir.jpg',quality=86,subsampling=0); Image.fromarray(mh).resize((2048,1024),Image.LANCZOS).save(V+'sehir_m.jpg',quality=85); Image.fromarray(sh).resize((2048,1024),Image.LANCZOS).save('/tmp/atl.jpg')
