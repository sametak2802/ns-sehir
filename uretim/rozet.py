import numpy as np,json,sys
from PIL import Image
V='/home/claude/oyun/varlik/'; d=json.load(open('/home/claude/oyun/src/car2.json')); raw=open(V+'arac2.bin','rb').read()
def yuk(ad,g='g0'):
    A=d[ad][g]; f=lambda k,t,s:np.frombuffer(raw,t,A[k][1],A[k][0]).reshape(-1,s); return f('pos',np.float32,3),f('uv',np.uint16,2)/65535.,f('i',np.uint16,3)
def tara(ad,yon,xs,ys,g='g0'):
    P,U,I=yuk(ad,g); V0,V1,V2=P[I[:,0]],P[I[:,1]],P[I[:,2]]; e1,e2=V1-V0,V2-V0; dr=np.array([0,0,1.*yon]); o0=-7*yon; O=np.full((len(ys),len(xs),2),-1.)
    h=np.cross(np.broadcast_to(dr,e2.shape),e2); a=(e1*h).sum(1); ok=np.abs(a)>1e-9; f=np.where(ok,1/np.where(ok,a,1),0)
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            s=np.array([x,y,o0])-V0; u=f*(s*h).sum(1); q=np.cross(s,e1); v=f*(q@dr); t=f*(e2*q).sum(1); m=ok&(u>=0)&(v>=0)&(u+v<=1)&(t>0)
            if m.any(): k=np.where(m)[0][t[m].argmin()]; w=1-u[k]-v[k]; O[j,i]=U[I[k,0]]*w+U[I[k,1]]*u[k]+U[I[k,2]]*v[k]
    return O
if __name__=='__main__':
    ad=sys.argv[1]; T=np.array(Image.open(V+f'ar_{ad}_rb.webp')); S=[]
    for yon in (1,-1):
        xs=np.linspace(-.75,.75,170)*(-yon if False else 1); ys=np.linspace(1.25,.25,113); O=tara(ad,yon,xs,ys); H,W=T.shape[:2]; c=T[(np.clip(O[...,1],0,.999)*H).astype(int),(np.clip(O[...,0],0,.999)*W).astype(int)].astype(float); r=c[...,:3]*(1-c[...,3:]/255*np.array([.25,.8,.8])); r[O[...,0]<0]=128; S.append(np.repeat(np.repeat(r,5,0),5,1))
    Image.fromarray(np.vstack(S).astype(np.uint8)).save('/tmp/roz.png')
