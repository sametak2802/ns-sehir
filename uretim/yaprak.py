# bitki atlası 2048x1024: iki yaprak kümesi, çiçekli küme, palmiye dalı, gövde kabuğu
import cairocffi as C, numpy as np, random, math, cv2
from PIL import Image
random.seed(5); np.random.seed(5); K=2; W,H=2048,1024
s=C.ImageSurface(C.FORMAT_ARGB32,W,H); c=C.Context(s); c.set_antialias(C.ANTIALIAS_BEST)
def yaprak(x,y,a,L,g,r,koyu=.75):
    c.save(); c.translate(x,y); c.rotate(a); 
    for s2 in (1,-1):
        c.move_to(0,0); c.curve_to(L*.25,s2*g,L*.7,s2*g*.9,L,0); c.line_to(0,0); k=1 if s2>0 else koyu; c.set_source_rgb(*[min(1,v*k) for v in r]); c.fill()
    c.restore()
def kume(x0,y0,w,h,taban,L,n,cicek=None):
    # kabarık öbekler: merkezler, her öbek üstten ışıklı
    ob=[]; 
    for i in range(26):
        a=random.uniform(0,6.283); r=math.sqrt(random.random())*.74; ob.append((.5+.5*r*math.cos(a)*.92,.5+.5*r*math.sin(a)*.88,random.uniform(.13,.21)))
    # dallar
    c.set_line_cap(C.LINE_CAP_ROUND)
    for ox,oy,r in ob[:16]:
        c.set_source_rgb(.20,.155,.11); c.set_line_width(5); c.move_to(x0+w*.5,y0+h*.86); c.curve_to(x0+w*.5,y0+h*.6,x0+w*(.5+ox)/2,y0+h*(oy+.2),x0+w*ox,y0+h*oy); c.stroke()
    Y=[]
    for i in range(n):
        ox,oy,r=random.choice(ob); a=random.uniform(0,6.283); q=math.sqrt(random.random())*r*(1.0 if random.random()<.9 else 1.25); X=ox+math.cos(a)*q; Z=oy+math.sin(a)*q
        if not(.03<X<.97 and .03<Z<.97): continue
        yk=random.random(); isik=.30+.62*yk**1.3+.34*(-math.sin(a)*q/r if math.sin(a)<0 else -math.sin(a)*q/r)*.9+.16*(.5-Z); Y.append((yk,X,Z,isik,a))
    Y.sort()
    for yk,X,Z,I,a in Y:
        I=max(.13,min(1.25,I)); t=random.random(); r=[taban[0]*(1+.35*t),taban[1]*(1+.12*t),taban[2]*(1-.2*t)]
        if cicek and yk>.45 and random.random()<.62: r=[v*random.uniform(.8,1.15) for v in cicek]
        r=[min(1,v*I*random.uniform(.86,1.14)) for v in r]; yaprak(x0+X*w,y0+Z*h,a+random.uniform(-1.4,1.4)+math.pi*0,L*random.uniform(.75,1.2),L*random.uniform(.24,.34),r)
h1=int(H*.66); w1=int(W/3)
kume(4,4,w1-8,h1-8,(.40,.50,.20),26,5200); kume(w1+4,4,w1-8,h1-8,(.31,.43,.19),20,7600); kume(2*w1+4,4,w1-8,h1-8,(.34,.44,.19),22,5600,(.86,.20,.46))
# palmiye dalı: u boyunca kök→uç, iki yanda ince yaprakçıklar
def dal(x0,yc,L,g):
    n=92; P=[]
    for i in range(n):
        t=(i+.5)/n; P.append((t,1)); P.append((t,-1))
    P.sort(key=lambda q:-q[0])
    for tur in (0,1):
        for t,sd in P:
            if random.random()<.05: continue
            en=(math.sin(min(1,t*1.55+.10)*math.pi/2)**.8)*(1-max(0,t-.45)/.55*.58); l=g*en*random.uniform(.90,1.06)*(1 if tur else .92); a=math.radians(66-34*t+random.uniform(-6,6)); x=x0+t*L*.955+(0 if tur else L*.004); y=yc
            dx,dy=math.cos(a),math.sin(a)*sd; ux,uy=x+dx*l,y+dy*l; sark=random.uniform(-.03,.06)*l; mx,my=x+dx*l*.55+sark,y+dy*l*.58
            en2=random.uniform(6.2,8.2)*(1-.40*t); q=(.50+.5*random.random()) if tur else .42; sari=random.random()**3
            r=((.42+.26*sari)*q,(.52+.10*sari)*q,(.19-.03*sari)*q)
            nx,ny=-dy,dx
            for s2,k in ((1,1.12),(-1,.72)):
                c.move_to(x,y); c.curve_to(x+dx*l*.2+nx*en2*s2,y+dy*l*.2+ny*en2*s2,mx+nx*en2*.9*s2,my+ny*en2*.9*s2,ux,uy); c.curve_to(mx,my,x+dx*l*.2,y+dy*l*.2,x,y); g2=C.LinearGradient(x,y,ux,uy); g2.add_color_stop_rgb(0,r[0]*k*.8,r[1]*k*.8,r[2]*k*.8); g2.add_color_stop_rgb(.72,min(1,r[0]*k*1.05),min(1,r[1]*k),r[2]*k); g2.add_color_stop_rgb(1,min(1,r[0]*k*1.35),r[1]*k*.98,r[2]*k*.9); c.set_source(g2); c.fill()
    for i in range(60): # sap
        t=i/60; c.set_source_rgb(.62-.16*t,.60-.08*t,.30-.06*t); c.set_line_width(9.5*(1-t)+1.6); c.move_to(x0+t*L,yc); c.line_to(x0+(t+1/60)*L,yc); c.stroke()
yD=int(H*.835); dal(4,yD,1740,H*.158)
# gövde kabuğu (döşenmez, v boyunca halkalar)
bx0=1776; bw=W-bx0; by0=int(H*.672); bh=H-by0
a=np.ndarray(buffer=s.get_data(),shape=(H,W,4),dtype=np.uint8).copy()
al=a[...,3:4].astype(np.float32)/255; rgb=a[...,2::-1].astype(np.float32)/255; rgb=np.where(al>.01,rgb/np.maximum(al,.01),0)
yy,xx=np.mgrid[0:bh,0:bw].astype(np.float32); n=cv2.resize(np.random.rand(40,14).astype(np.float32),(bw,bh),interpolation=cv2.INTER_CUBIC); n2=cv2.resize(np.random.rand(bh//2,bw//10).astype(np.float32),(bw,bh)); n3=cv2.resize(np.random.rand(bh//14,bw//2).astype(np.float32),(bw,bh))
halka=((yy+n*9)/bh*22)%1; g=.54+.16*(n-.5)+.10*(n2-.5)+.16*(n3-.5); g*=1-.42*np.exp(-((halka-.06)/.07)**2)+.13*np.exp(-((halka-.2)/.1)**2); g=np.clip(g,0,1)
kab=np.dstack([g*1.0,g*.93,g*.83]); rgb[by0:,bx0:]=kab; al[by0:,bx0:]=1
A=al[...,0]; # saydam yerlere komşu renk
M=(A>.5).astype(np.float32)[...,None]; out=rgb.copy(); bos=M[...,0]<.5
for k in (5,13,41,121):
    t=cv2.blur(rgb*M,(k,k)); w=cv2.blur(M,(k,k))[...,None]; ok=bos&(w[...,0]>.002); out[ok]=(t/np.maximum(w,1e-4))[ok]; bos&=~ok
o=np.dstack([np.clip(out*255+.5,0,255),A*255]).astype(np.uint8)
Image.fromarray(o).save('/home/claude/oyun/varlik/yaprak.webp',quality=88,alpha_quality=95,method=6,exact=True)
z=np.full((H,W,3),(.75,.62,.50),np.float32); p=z*(1-A[...,None])+out[...,::-1]*A[...,None]; cv2.imwrite('/tmp/yap.jpg',(p*255).clip(0,255).astype(np.uint8))
