# arabaları yandan dik izdüşümle çizer; kapı çokgeni seçmek ve kabuk derinliği (x) okumak için
import numpy as np,json,cv2
from PIL import Image
V='../varlik/'; d=json.load(open('../src/car2.json')); raw=open(V+'arac2.bin','rb').read(); PX=200
def yuk(ad,g='g0'):
    A=d[d[ad].get('ayni',ad)][g]; f=lambda k,t,s:np.frombuffer(raw,t,A[k][1],A[k][0]).reshape(-1,s); return f('pos',np.float32,3),f('uv',np.uint16,2)/65535.,f('i',np.uint16,3)
def ciz(ad,s=1):
    P,U,I=yuk(ad); T=np.array(Image.open(V+f'ar_{ad}_rb.webp')).astype(np.float32); z0,z1=P[:,2].min()-.05,P[:,2].max()+.05; y1=P[:,1].max()+.05; W,H=int((z1-z0)*PX),int(y1*PX)+4; D=np.full((H,W),-9.,np.float32); C=np.full((H,W,3),255,np.float32); K=np.zeros((H,W),bool)
    X=(P[:,2]-z0)*PX; Y=(y1-P[:,1])*PX; th,tw=T.shape[:2]
    for t in I:
        a,b,c=P[t]*[s,1,1]; n=np.cross(b-a,c-a); 
        x,y=X[t],Y[t]; ar=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(ar)<1e-3: continue
        xa,xb,ya,yb=int(max(0,np.floor(x.min()))),int(min(W-1,np.ceil(x.max()))),int(max(0,np.floor(y.min()))),int(min(H-1,np.ceil(y.max()))); 
        if xb<xa or yb<ya: continue
        gx,gy=np.meshgrid(np.arange(xa,xb+1)+.5,np.arange(ya,yb+1)+.5); w1=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/ar; w2=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/ar; w0=1-w1-w2; m=(w0>=-.002)&(w1>=-.002)&(w2>=-.002)
        if not m.any(): continue
        dx=w0*a[0]+w1*b[0]+w2*c[0]; q=D[ya:yb+1,xa:xb+1]; m&=dx>q
        if not m.any(): continue
        q[m]=dx[m]; u=w0*U[t[0],0]+w1*U[t[1],0]+w2*U[t[2],0]; v=w0*U[t[0],1]+w1*U[t[1],1]+w2*U[t[2],1]; col=T[np.clip(v*th,0,th-1).astype(int),np.clip(u*tw,0,tw-1).astype(int)]; nn=abs(n[0])/(np.linalg.norm(n)+1e-9); r=col[...,:3]*(1-col[...,3:]/255*np.array([.25,.45,.6]))*(.45+.55*nn); C[ya:yb+1,xa:xb+1][m]=r[m]
    return C,D,z0,y1
def izgara(C,z0,y1,ad):
    i=C[...,::-1].clip(0,255).astype(np.uint8).copy(); H,W=i.shape[:2]
    for q in range(int(np.ceil(z0*10)),99):
        x=int((q/10-z0)*PX)
        if x>=W: break
        cv2.line(i,(x,0),(x,H),(0,220,220) if q%5==0 else (150,170,90),1); 
        if q%5==0: cv2.putText(i,f'{q/10:.1f}',(x+2,12),0,.42,(0,0,255),1)
    for q in range(0,40):
        y=int((y1-q/10)*PX)
        if y<0: break
        cv2.line(i,(0,y),(W,y),(0,220,220) if q%5==0 else (150,170,90),1)
        if q%5==0: cv2.putText(i,f'{q/10:.1f}',(2,y-2),0,.42,(0,0,255),1)
    cv2.putText(i,ad,(W//2-60,H-8),0,.8,(0,0,255),2); return i
if __name__=='__main__':
    L=['astra','audi','dogan','murat','saratoga','ae86','z32','camaro','charger','evo','supra','r34','suv','pickup','spor','amb','bus']; G=[]
    for ad in L:
        C,D,z0,y1=ciz(ad); np.savez(f'/tmp/yan_{ad}.npz',C=C,D=D,z0=z0,y1=y1); i=izgara(C,z0,y1,ad); 
        if ad=='bus': i=i[:,-960:]
        k=min(1,960/i.shape[1]); i=cv2.resize(i,None,fx=k,fy=k,interpolation=cv2.INTER_AREA); G.append(i); print(ad,i.shape,round(z0,2),flush=True)
    for n in range(3):
        g=G[n*6:n*6+6]; R=[]
        for q in range(0,len(g),2):
            r=g[q:q+2]; h=max(x.shape[0] for x in r); r=[cv2.copyMakeBorder(x,0,h-x.shape[0]+6,0,960-x.shape[1]+6,cv2.BORDER_CONSTANT,value=(40,40,40)) for x in r]
            if len(r)<2: r.append(np.full_like(r[0],40))
            R.append(np.hstack(r))
        cv2.imwrite(f'/tmp/yan{n}.jpg',np.vstack(R),[1,88])
