# spor arabanın arkasına far şeridi, siyah panel, difüzör, egzoz ve motor kapağı ızgarası ekler
import numpy as np,json,shutil,os
from PIL import Image
J='/home/claude/oyun/src/car2.json'; B='/home/claude/oyun/varlik/arac2.bin'
if not os.path.exists('out/arac2_0.bin'): shutil.copy(B,'out/arac2_0.bin'); shutil.copy(J,'out/car2_0.json')
d=json.load(open('out/car2_0.json')); raw=bytearray(open('out/arac2_0.bin','rb').read()); S=d['spor']
tex=np.array(Image.open('/home/claude/oyun/varlik/ar_spor_rb.webp')).astype(float); nor=np.array(Image.open('/home/claude/oyun/varlik/ar_spor_nb.webp')).astype(float); print(tex.shape,nor.shape)
def al(A,k,t,s): o,n=A[k]; return np.frombuffer(bytes(raw),t,n,o).reshape(-1,s) if s>1 else np.frombuffer(bytes(raw),t,n,o)
G=S['g0']; P=al(G,'pos',np.float32,3); I=al(G,'i',np.uint16,3); UV=al(G,'uv',np.uint16,2)/65535.; print(P.min(0),P.max(0),len(P),len(I))
# doku örnekleri: koyu mat, kırmızı lamba, metal
H,W=tex.shape[:2]; c=UV[I].mean(1); px=(np.clip(c[:,0]*W,0,W-1)).astype(int),(np.clip(c[:,1]*H,0,H-1)).astype(int); R=tex[px[1],px[0]]; Q=nor[px[1],px[0]]
def sec(k,ad): i=np.where(k)[0]; a=np.linalg.norm(np.cross(P[I[i,1]]-P[I[i,0]],P[I[i,2]]-P[I[i,0]]),axis=1); j=i[a.argmax()]; print(ad,len(i),R[j],Q[j]); return c[j]
uvK=sec((R[:,3]<20)&(R[:,:3].max(1)<40)&(Q[:,3]<150),'koyu'); uvL=sec((R[:,3]<20)&(R[:,0]>120)&(R[:,1]<60)&(Q[:,3]>225),'lamba'); uvM=sec((R[:,3]<20)&(R[:,:3].min(1)>90)&(R[:,:3].max(1)<235)&(Q[:,3]<225),'metal')
V0,V1,V2=P[I[:,0]],P[I[:,1]],P[I[:,2]]
def isin(o,dr):
    e1,e2=V1-V0,V2-V0; h=np.cross(dr,e2); a=(e1*h).sum(1); ok=np.abs(a)>1e-9; f=np.where(ok,1/np.where(ok,a,1),0); s=o-V0; u=f*(s*h).sum(1); q=np.cross(s,e1); v=f*(q@dr); t=f*(e2*q).sum(1); m=ok&(u>=-.001)&(v>=-.001)&(u+v<=1.002)&(t>1e-4); return t[m].min() if m.any() else None
def arka(x,y,ofs):
    t=isin(np.array([x,y,-6.]),np.array([0,0,1.])); return None if t is None else np.array([x,y,-6+t-ofs])
def ust(x,z,ofs):
    t=isin(np.array([x,4.,z]),np.array([0,-1.,0])); return None if t is None else np.array([x,4-t+ofs,z])
VP,VN,VU,VI=[],[],[],[]
def dort(a,b,c2,e,uv,n):
    k=len(VP); nn=np.cross(b-a,e-a); nn=nn/np.linalg.norm(nn); 
    if nn@np.array(n)<0: a,b,c2,e=b,a,e,c2; nn=-nn
    for p in (a,b,c2,e): VP.append(p);VN.append(nn);VU.append(uv)
    VI.extend([[k,k+1,k+2],[k,k+2,k+3]])
def serit(x0,x1,y0,y1,ofs,uv,n=16):
    X=np.linspace(x0,x1,n+1); Yk=np.linspace(y0,y1,max(2,int((y1-y0)/.05)+2))
    for j in range(len(Yk)-1):
        A=[(arka(x,Yk[j],ofs),arka(x,Yk[j+1],ofs)) for x in X]
        for i in range(n):
            q=[A[i][0],A[i+1][0],A[i+1][1],A[i][1]]
            if any(v is None for v in q): continue
            dort(*q,uv,(0,0,-1))
serit(-.80,.80,.50,.70,.016,uvK); serit(-.77,.77,.605,.66,.028,uvL); [serit(s*a,s*b,.525,.575,.028,uvL,4) for s in (1,-1) for a,b in ((.42,.72),)]
serit(-.62,.62,.20,.33,.016,uvK,10)
for s in (1,-1):
    for x in (.30,.42):
        n=10; z=arka(s*x,.27,0); z=(z[2] if z is not None else P[:,2].min())
        for i in range(n):
            a,b=i/n*2*np.pi,(i+1)/n*2*np.pi; f=lambda t,r,zz:np.array([s*x+np.cos(t)*r,.27+np.sin(t)*r,zz]); dort(f(a,.052,z+.02),f(b,.052,z+.02),f(b,.052,z-.07),f(a,.052,z-.07),uvM,(np.cos((a+b)/2),np.sin((a+b)/2),0)); dort(f(a,.052,z-.07),f(b,.052,z-.07),f(b,.042,z-.07),f(a,.042,z-.07),uvM,(0,0,-1)); dort(f(a,.042,z-.055),f(b,.042,z-.055),f(b,.001,z-.055),f(a,.001,z-.055),uvK,(0,0,-1))
# motor kapağı ızgarası: arka camın üstünde yatay lameller
zr=np.linspace(-1.42,-.62,8)
for z in zr:
    X=np.linspace(-.52,.52,7); T=[ust(x,z,.012) for x in X]; U=[ust(x,z+.075,.012) for x in X]
    for i in range(6):
        if any(v is None for v in (T[i],T[i+1],U[i],U[i+1])): continue
        up=np.array([0,.035,0]); dort(T[i]+up,T[i+1]+up,U[i+1],U[i],uvK,(0,1,0)); dort(T[i],T[i+1],T[i+1]+up,T[i]+up,uvK,(0,0,-1))
VP=np.array(VP,np.float32); VN=np.array(VN); VU=np.array(VU); VI=np.array(VI); print('ek üçgen',len(VI),VP.min(0),VP.max(0))
for g in ('g0','g1','g2'):
    A=S[g]; p=al(A,'pos',np.float32,3); n=al(A,'nor',np.int8,3); u=al(A,'uv',np.uint16,2); i=al(A,'i',np.uint16,1); N={}
    vi=VI; k=vi.max()+1
    for ad,x in (('pos',np.concatenate([p,VP[:k]]).astype(np.float32)),('nor',np.concatenate([n,(VN[:k]*127).round().astype(np.int8)])),('uv',np.concatenate([u,(VU[:k]*65535).round().astype(np.uint16)])),('i',np.concatenate([i,(vi.ravel()+len(p)).astype(np.uint16)]))):
        while len(raw)%4: raw.append(0)
        N[ad]=[len(raw),int(x.size)]; raw+=x.tobytes()
    A.update(N)
open(B,'wb').write(raw); json.dump(d,open(J,'w'),separators=(',',':')); print(len(raw))
