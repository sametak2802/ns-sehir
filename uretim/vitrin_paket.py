# odaları tek dokuya topla: 2 sütun x 6 satır, karekök kodlu
import numpy as np
from PIL import Image
G=dict(market=.85,bar=5.0,pizza=2.2,oto=1.5,eczane=.46,berber=1.9,camasir=.62,lobi=2.0,kitap=2.6,galeri=.62,spor=.80,ofis=.80); L=[]
for a in G:
    p=np.maximum(np.load(f'/home/claude/dl/vit/{a}.npy'),0)*G[a]; p[:6]=p[6:7]; p[-5:]=p[-6:-5]; p[:,:7]=p[:,7:8]; p[:,-7:]=p[:,-8:-7]; m=p.max(2,keepdims=True)+1e-6; t=m*(1+m/30)/(1+m*.55); x=np.sqrt(np.clip(p/m*t,0,1)); L.append((x*255+.5).astype(np.uint8)); print(a,x.mean().round(2))
A=np.vstack([np.hstack(L[i:i+2]) for i in range(0,12,2)]); print(A.shape); Image.fromarray(A).save('/home/claude/oyun/varlik/vitrin.webp',quality=88,method=6)
