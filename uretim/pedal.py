# bisiklet sürme klibi: mevcut hareket dosyasına ekler (iki kemik ters kinematik)
import numpy as np,json,math
V='/home/claude/oyun/varlik/hareket.bin'; J='/home/claude/oyun/src/an.json'
an=json.load(open(J)); an['klip']=[k for k in an['klip'] if k['ad']!='pedal']; N0=sum(k['n'] for k in an['klip']); KB=20
raw=open(V,'rb').read(); tot=len(raw)//(KB*8+6); Q=np.frombuffer(raw,np.int16,tot*KB*4).reshape(tot,KB,4)[:N0]/32767.; P=np.frombuffer(raw,np.int16,tot*3,tot*KB*8).reshape(tot,3)[:N0]/8000.
PAR=json.load(open('/home/claude/oyun/src/av.json'))['par']
rest=np.load('/home/claude/dl/out/rest_p1.npy'); RR=rest[:,:9].reshape(20,3,3); RP=rest[:,9:]; off=np.array([RR[PAR[i]].T@(RP[i]-RP[PAR[i]]) if PAR[i]>=0 else np.zeros(3) for i in range(20)])
def M(q): x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
def quat(m):
    t=np.trace(m); q=np.zeros(4)
    if t>0: s=math.sqrt(t+1)*2; q[3]=s/4; q[0]=(m[2,1]-m[1,2])/s; q[1]=(m[0,2]-m[2,0])/s; q[2]=(m[1,0]-m[0,1])/s
    else:
        i=int(np.argmax(np.diag(m))); j=(i+1)%3; k=(i+2)%3; s=math.sqrt(1+m[i,i]-m[j,j]-m[k,k])*2; q[i]=s/4; q[3]=(m[k,j]-m[j,k])/s; q[j]=(m[j,i]+m[i,j])/s; q[k]=(m[k,i]+m[i,k])/s
    return q/np.linalg.norm(q)
def rotx(a): c,s=math.cos(a),math.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def align(R0,ax,d):
    a=R0@ax; a=a/np.linalg.norm(a); d=d/np.linalg.norm(d); v=np.cross(a,d); c=a@d
    if c<-.9999: return R0
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return (np.eye(3)+K+K@K/(1+c))@R0
def fk(q,p):
    G=np.zeros((20,3)); G[0]=p
    for i in range(1,20): G[i]=G[PAR[i]]+q[PAR[i]]@off[i]
    return G
def ik(q,p,u,f,h,target,pole,uc=None):
    G=fk(q,p); S=G[u]; L1,L2=np.linalg.norm(off[f]),np.linalg.norm(off[h]); t=np.array(target,float)-S; d=min(np.linalg.norm(t),(L1+L2)*.99); t=t/np.linalg.norm(t); a=math.acos(max(-1,min(1,(L1*L1+d*d-L2*L2)/(2*L1*d)))); po=np.array(pole,float); po=po-t*(po@t); po/=np.linalg.norm(po); e=S+L1*(t*math.cos(a)+po*math.sin(a)); hh=S+t*d
    q[u]=align(RR[u],off[f],e-S); q[f]=align(RR[f],off[h],hh-e)
    if uc is not None: q[h]=uc
q0=np.array([M(v) for v in Q[0]]); p0=P[0]; N=24; o=[];pp=[]
for i in range(N):
    f=i/N*2*math.pi; q=q0.copy(); eg=.38
    for b in (0,1,2,3,6,10): q[b]=rotx(eg*(.55 if b==0 else 1))@q0[b]
    q[4]=rotx(eg*.35)@q0[4]; q[5]=rotx(-.02)@q0[5]
    p=np.array([.008*math.sin(f),.985+.006*math.cos(2*f),-.24])
    for s,u,ph in ((1,14,f),(-1,17,f+math.pi)): # sol +x
        t=(s*.115,.30+.165*math.cos(ph)+.10,.05+.165*math.sin(ph)-.05); ik(q,p,u,u+1,u+2,t,(s*.10,.3,1),rotx(.18*math.sin(ph)+.10)@RR[u+2])
    for s,u in ((1,7),(-1,11)): ik(q,p,u,u+1,u+2,(s*.29,1.07,.33),(s*.9,-.8,-.2)); q[u+2]=align(RR[u+2],off[u+2] if False else off[u+1],np.array([-s*.12,-.10,1.]))
    o.append([quat(m) for m in q]); pp.append(p)
an['klip'].append({'ad':'pedal','bas':N0,'n':N,'fps':24.0,'hiz':0,'loop':True})
Q2=np.concatenate([Q,np.array(o)]); P2=np.concatenate([P,np.array(pp)])
open(V,'wb').write((Q2*32767).round().astype(np.int16).tobytes()+(P2*8000).round().astype(np.int16).tobytes()); json.dump(an,open(J,'w')); print(N0,len(Q2),len(open(V,'rb').read()))
