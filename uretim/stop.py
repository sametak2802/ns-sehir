# arka lambalar kırmızı olsun, kalan rozet izi silinsin (doku üzerinde ışınla bulunan pikseller)
import numpy as np,sys
from PIL import Image
from rozet import V,tara
IS={'evo':(.655,.81,.30,.14),'supra':(.44,.785,.34,.12),'audi':(.57,.88,.30,.14),'polis':(.57,.88,.30,.14),'z32':(.45,.775,.42,.13)}
for ad,(cx,cy,gx,gy) in IS.items():
    if len(sys.argv)>1 and ad not in sys.argv: continue
    O=[]; 
    for s in (1,-1): O.append(tara({'polis':'audi'}.get(ad,ad),1,s*np.arange(cx-gx,cx+gx,.0036),np.arange(cy-gy,cy+gy,.0036)).reshape(-1,2))
    O=np.concatenate(O); O=O[O[:,0]>=0]; roz=None
    if ad=='evo': roz=tara(ad,1,np.arange(-.05,.05,.0022),np.arange(.86,.975,.0022)).reshape(-1,2); roz=roz[roz[:,0]>=0]
    for k in 'bk':
        fr,fn=V+f'ar_{ad}_r{k}.webp',V+f'ar_{ad}_n{k}.webp'; T=np.array(Image.open(fr)).copy(); N=np.array(Image.open(fn)).copy(); H,W=T.shape[:2]; x,y=(O[:,0]*W).astype(int),(O[:,1]*H).astype(int); c=T[y,x].astype(int); m=(c[:,3]<40)&(np.abs(c[:,:3]-[27,30,38]).max(1)<16); M=np.zeros((H,W),bool)
        for a in range(-1,2):
            for b in range(-1,2): M[np.clip(y[m]+a,0,H-1),np.clip(x[m]+b,0,W-1)]=1
        t2=T.astype(int); M&=(t2[...,3]<60)&(np.abs(t2[...,:3]-[27,30,38]).max(2)<24); T[M]=[132,14,12,0]; h2,w2=N.shape[:2]; assert (h2,w2)==(H,W); N[M,3]=255
        if roz is not None:
            x,y=(roz[:,0]*W).astype(int),(roz[:,1]*H).astype(int); r=2 if k=='b' else 1
            for a in range(-r,r+1):
                for b in range(-r,r+1): yy,xx=np.clip(y+a,0,H-1),np.clip(x+b,0,W-1); T[yy,xx]=[250,250,250,255]
        Image.fromarray(T).save(fr,quality=92,alpha_quality=95,exact=True,method=6); Image.fromarray(N).save(fn,quality=92,alpha_quality=95,exact=True,method=6); print(ad,k,int(M.sum()))
