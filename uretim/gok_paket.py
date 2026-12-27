import numpy as np,cv2,sys
from PIL import Image
W,H=6144,1024
a=np.fromfile('/tmp/bl.raw',np.uint8).reshape(H,W,4).copy()
# saydam yerlerin rengini komşudan doldur (küçülürken koyu kenar olmasın)
c=a[...,:3].astype(np.float32); m=(a[...,3:]>8).astype(np.float32); top=c*m; w=m.copy(); out=c.copy(); bos=m[...,0]<.5
for k in (5,17,65):
    t=cv2.blur(top,(k,k)); s=cv2.blur(w,(k,k))[...,None]; y=t/np.maximum(s,1e-4); ok=bos&(s[...,0]>1e-3); out[ok]=y[ok]; bos=bos&~ok
out[bos]=235; a[...,:3]=np.clip(out,0,255).astype(np.uint8)
np.save('/home/claude/dl/out/gok.npy',a)
Image.fromarray(a).save('/home/claude/oyun/varlik/gok.webp',quality=86,alpha_quality=90,method=6,exact=True)
