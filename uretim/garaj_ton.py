import numpy as np
from PIL import Image
r=np.maximum(np.load('temiz.npy'),0)*2.3; m=r.max(2,keepdims=True)+1e-6; t=lambda v:v*(1+v/9)/(1+v*.82)
a=t(r); b=r*(np.minimum(t(m),1.0)/m); x=np.clip(a*.18+b*.82,0,1)**(1/2.2); Image.fromarray((x*255+.5).astype(np.uint8)).save('/home/claude/oyun/varlik/garaj.webp',quality=90,method=6)
