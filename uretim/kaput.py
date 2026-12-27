# arabaların kaput sınırını üstten yükseklik haritasından bulur -> ../src/kaput.json
import numpy as np,json,cv2
V='../varlik/'; d=json.load(open('../src/car2.json')); raw=open(V+'arac2.bin','rb').read(); K=json.load(open('../src/kapi.json')); PX=60
def yuk(ad,g='g0'):
    A=d[d[ad].get('ayni',ad)][g]; f=lambda k,t,s:np.frombuffer(raw,t,A[k][1],A[k][0]).reshape(-1,s); return f('pos',np.float32,3),f('i',np.uint16,3)
def ust(ad):
    P,I=yuk(ad); z0,z1=P[:,2].min(),P[:,2].max(); w=1.15; W=int(2*w*PX); H=int((z1-z0)*PX)+2; D=np.zeros((H,W),np.float32)
    X=(P[:,0]+w)*PX; Z=(z1-P[:,2])*PX
    for t in I:
        x,y=X[t],Z[t]; ar=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
        if abs(ar)<1e-4: continue
        a,b,c,e=int(max(0,x.min())),int(min(W-1,np.ceil(x.max()))),int(max(0,y.min())),int(min(H-1,np.ceil(y.max())))
        gx,gy=np.meshgrid(np.arange(a,b+1)+.5,np.arange(c,e+1)+.5); w1=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/ar; w2=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/ar; w0=1-w1-w2; m=(w0>=-.01)&(w1>=-.01)&(w2>=-.01)
        q=D[c:e+1,a:b+1]; h=w0*P[t[0],1]+w1*P[t[1],1]+w2*P[t[2],1]; q[m]=np.maximum(q[m],h[m])
    return D,z1,w
O={};R=[]
for ad,k in K.items():
    if ad=='bus': continue
    D,zm,w=ust(ad); c=int(w*PX); kz=max(p[0] for p in k['p']); pr=np.median(D[:,c-14:c+15],axis=1); Z=lambda i:zm-(i+.5)/PX; n=len(pr); g=lambda z:int(np.clip((zm-z)*PX,0,n-1))
    # cam dibi: kapı önünden ileri giderken eğimin yattığı yer
    i=g(kz+.02); 
    while i>12 and (pr[i]-pr[i-9])/(9/PX)>.24: i-=1
    ic=i-3; zc=Z(ic); yc=pr[ic]
    j=3
    while j<ic-10 and (pr[j]<yc-.42 or (pr[j+7]-pr[j])/(7/PX)>.50): j+=1
    zf=Z(j)-.05; yf=pr[g(zf)]
    def yan(z):
        s=D[g(z)]; y0=np.median(s[c-10:c+11]); x=8
        while x<w*PX-3 and min(s[c+x],s[c-x])>y0-.085: x+=1
        return x/PX
    xs=[yan(z) for z in np.linspace(zc-.0,zf+.0,9)]; x0,x1=np.median(xs[:4])*.93,np.median(xs[-4:])*.90; x0,x1=min(x0,k['w']*.90),min(x1,k['w']*.86)
    O[ad]=[round(float(v),3) for v in (zc,zf,x0,x1,yc,yf)]; print(ad,O[ad],'kapi',round(kz,2),'on',round(float(zm),2))
    im=cv2.applyColorMap(np.clip(D/1.5*255,0,255).astype(np.uint8),cv2.COLORMAP_VIRIDIS); q=lambda x,z:(int((x+w)*PX),int((zm-z)*PX)); cv2.polylines(im,[np.array([q(-x0,zc),q(x0,zc),q(x1,zf),q(-x1,zf)])],True,(0,0,255),1); im=im[:170]; im=cv2.copyMakeBorder(im,0,170-im.shape[0],0,0,cv2.BORDER_CONSTANT); cv2.putText(im,ad,(3,166),0,.5,(255,255,255),1); R.append(im)
while len(R)%8: R.append(R[0]*0)
cv2.imwrite('/tmp/uc.jpg',cv2.resize(np.vstack([np.hstack(R[i:i+8]) for i in range(0,len(R),8)]),None,fx=1.6,fy=1.6)); json.dump(O,open('../src/kaput.json','w'),separators=(',',':'))
