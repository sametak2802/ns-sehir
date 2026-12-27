import numpy as np, random, math, sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
rng=np.random.default_rng(7); random.seed(7)
S=1024; O=512
def load(n,size=S,crop=None):
    im=Image.open(f'tex/{n}').convert('RGB')
    if crop: w=im.width; im=im.crop((0,0,int(w*crop),int(w*crop)))
    if im.height<im.width: 
        t=Image.new('RGB',(im.width,im.width)); t.paste(im,(0,0)); t.paste(im.transpose(Image.FLIP_TOP_BOTTOM),(0,im.height)); im=t
    return np.asarray(im.resize((size,size),Image.LANCZOS)).astype(np.float32)/255
def lum(a): return a.mean(2,keepdims=True)
def norm(a,m): return np.clip(a*(m/ max(a.mean(),.01)),0,1)
def desat(a,k): l=lum(a); return l+(a-l)*(1-k)
def noise(oct=5,s=S,seed=0):
    r=np.random.default_rng(seed); o=np.zeros((s,s),np.float32); amp=1;t=0
    for i in range(oct):
        n=4*2**i; g=r.random((n,n)).astype(np.float32); g=np.concatenate([g,g[:1]],0);g=np.concatenate([g,g[:,:1]],1)
        im=Image.fromarray(g).resize((s+s//n,s+s//n),Image.BICUBIC).crop((0,0,s,s)); o+=np.asarray(im)*amp; t+=amp; amp*=.55
    return o/t
def toim(a): return Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8))
def toar(i): return np.asarray(i.convert('RGB')).astype(np.float32)/255
L=[];M=[]
def add(c,m=None,name=''):
    if isinstance(c,np.ndarray): c=toim(c)
    if m is None: m=Image.new('L',(S,S),0)
    if isinstance(m,np.ndarray): m=toim(m)
    L.append(c.convert('RGB').resize((O,O),Image.LANCZOS)); M.append(m.convert('L').resize((O,O),Image.LANCZOS)); print(len(L)-1,name)
n1=noise(6,seed=1)[...,None]; n2=noise(4,seed=2)[...,None]
# 0 asphalt
a=norm(desat(load('Asphalt010_Color.png'),.6),.27)*(.72+.56*n2); im=toim(a); d=ImageDraw.Draw(im)
for k in range(5):
    x,y=random.random()*S,random.random()*S; an=random.random()*6.28
    for j in range(60):
        an+=random.uniform(-.6,.6); nx,ny=x+math.cos(an)*16,y+math.sin(an)*16
        for ox in(-S,0,S):
            for oy in(-S,0,S): d.line((x+ox,y+oy,nx+ox,ny+oy),fill=(38,38,40),width=random.choice((2,3)))
        x,y=nx,ny
x=300;d.rectangle((x,480,x+260,760),fill=(48,49,52));add(ImageChops.blend(im,toim(a),.35),name='asphalt')
# 1 sidewalk
a=norm(desat(load('Concrete034_Color.jpg'),.5),.55)*(.8+.4*n1); im=toim(a);d=ImageDraw.Draw(im)
for i in range(4):
    for j in range(4):
        x,y=i*256,j*256; k=random.uniform(.93,1.06); t=im.crop((x,y,x+256,y+256)).point(lambda v:int(v*k)); im.paste(t,(x,y)); d.rectangle((x,y,x+255,y+255),outline=(88,86,84),width=4); d.line((x+4,y+5,x+250,y+5),fill=(165,163,158),width=2)
for k in range(26): x,y=random.random()*S,random.random()*S;r=random.uniform(3,8); d.ellipse((x,y,x+r*1.4,y+r),fill=(80,78,76))
add(im,name='sidewalk')
a=load('Ground003_Color.jpg'); g=desat(norm(a,.34),.35)*np.array([.92,1.02,.74]); add(g*(.75+.5*n2),name='grass')
yy=np.arange(S)[:,None,None]/S; rp=np.sin((yy*34+n2*5+n1*1.2)*2*np.pi)*.5+.5; add(norm(load('Ground033_Color.jpg'),.70)*(.82+.26*n1)*(.93+.10*rp),name='sand')
add(norm(desat(load('Concrete034_Color.jpg'),.3),.52)*(.7+.6*n2),name='concrete')
a=norm(desat(load('Asphalt003_Color.jpg'),.3),.42)*(.7+.6*n2);im=toim(a);d=ImageDraw.Draw(im)
for i in range(0,S,256): d.line((i,0,i,S),fill=(80,80,82),width=6)
for k in range(5): x,y=random.randrange(100,800),random.randrange(100,800); d.rectangle((x,y,x+random.randrange(60,180),y+random.randrange(60,160)),fill=(98,97,95),outline=(70,70,70),width=4)
add(im,name='roof')
# 6 paint
w=norm(desat(load('Concrete034_Color.jpg'),1),.86)*(.75+.4*n1); wear=(noise(7,seed=9)[...,None]>.70)*.14; add(w*(1-wear),name='paint')
add(norm(load('PavingStones072_Color.jpg'),.42)*(.8+.4*n1),name='paving')
# windows
def glass(im,m,box,style=0,cur=None,mull=(1,1),frame=(210,208,200),fw=10,deep=8):
    x0,y0,x1,y1=[int(v) for v in box]; d=ImageDraw.Draw(im); dm=ImageDraw.Draw(m)
    d.rectangle((x0-fw,y0-fw,x1+fw,y1+fw),fill=frame); 
    d.rectangle((x0-fw,y0-fw,x1+fw,y1+fw),outline=tuple(int(c*.55) for c in frame),width=2)
    w,h=x1-x0,y1-y0; yy=np.linspace(0,1,h)[:,None,None]; xx=np.linspace(0,1,w)[None,:,None]
    top=np.array([.42,.52,.60]);bot=np.array([.10,.13,.16]); g=top*(1-yy)**1.5*.75+bot*(1-(1-yy)**1.5); g=np.broadcast_to(g,(h,w,3)).copy()
    k=(xx+yy*.7+rng.random())%1; g*=1+.28*((k>.35)&(k<.55)); g*=.85+.3*rng.random()
    if cur is None: cur=rng.random()<.6
    mk=np.full((h,w),.95,np.float32)
    if cur:
        cw=rng.uniform(.18,.42); c=np.array([.62,.58,.5])*rng.uniform(.55,.95); fold=.85+.15*np.sin(xx*w/7)
        mm=((xx<cw)|(xx>1-cw))
        g=np.where(mm,g*.45+c*fold*.55,g); mk=np.where(mm[...,0]|False,.72,mk) if mm.shape[0]==h else np.where(np.broadcast_to(mm[...,0],(h,w)),.72,mk)
    if rng.random()<.35:
        b=rng.uniform(.2,.6); g=np.where(yy<b,g*.4+np.array([.7,.68,.62])*(.42+.1*np.sin(yy*h/3.2)),g); mk=np.where(np.broadcast_to((yy<b)[...,0],(h,w)),.6,mk)
    g[:deep]*=.45; g[:,:deep//2]*=.6
    im.paste(toim(g),(x0,y0)); m.paste(toim(mk),(x0,y0))
    f2=max(4,fw-4)
    for i in range(1,mull[0]): 
        x=x0+w*i//mull[0]; d.rectangle((x-f2//2,y0,x+f2//2,y1),fill=frame); dm.rectangle((x-f2//2,y0,x+f2//2,y1),fill=0)
    for i in range(1,mull[1]):
        y=y0+h*i//mull[1]; d.rectangle((x0,y-f2//2,x1,y+f2//2),fill=frame); dm.rectangle((x0,y-f2//2,x1,y+f2//2),fill=0)
def shade(im,box,k,blur=8):
    s=Image.new('L',im.size,255); ImageDraw.Draw(s).rectangle(box,fill=int(255*k)); s=s.filter(ImageFilter.GaussianBlur(blur)); return Image.composite(im,Image.new('RGB',im.size,(0,0,0)),s)
def stain(im,x0,x1,y,h,k=.2):
    a=np.asarray(im).astype(np.float32); H=min(h,S-y); f=np.linspace(k,0,H)[:,None,None]*(.5+.5*noise(5,seed=int(x0+y))[y:y+H,x0:x1,None]); e=np.minimum(1,np.minimum(np.arange(x1-x0),np.arange(x1-x0)[::-1])/ (max(12,(x1-x0)*.3)))[None,:,None]; e2=np.minimum(1,np.arange(H)/30.)[:,None,None] if k>.31 and h>300 else 1; a[y:y+H,x0:x1]*=1-f*e*e2; return Image.fromarray(a.astype(np.uint8))
def ac(im,x,y):
    im=shade(im,(x-4,y+6,x+96,y+84),.5,8); d=ImageDraw.Draw(im); d.rectangle((x,y,x+92,y+66),fill=(196,194,186),outline=(120,118,112),width=3); d.ellipse((x+34,y+8,x+84,y+58),fill=(88,88,86),outline=(140,140,136),width=3)
    for r in (8,15,21): d.ellipse((x+59-r,y+33-r,x+59+r,y+33+r),outline=(150,150,146),width=2)
    for i in range(5): d.line((x+6,y+12+i*10,x+28,y+12+i*10),fill=(140,138,132),width=3)
    return im
def facade(base,win,mull,frame,fw=10,sill=True,lint=None,acs=.3,band=None,name='',curt=None):
    im=toim(base); m=Image.new('L',(S,S),0)
    for j in range(2):
        if band: ImageDraw.Draw(im).rectangle((0,j*512,S,j*512+band[0]),fill=band[1]); im=shade(im,(0,j*512+band[0],S,j*512+band[0]+10),.6,5)
        for i in range(2):
            x,y=i*512,j*512; b=(x+win[0],y+win[1],x+win[2],y+win[3])
            im=shade(im,(b[0]-fw-6,b[1]-fw-6,b[2]+fw+10,b[3]+fw+14),.55,9)
            glass(im,m,b,mull=mull,frame=frame,fw=fw,cur=curt)
            d=ImageDraw.Draw(im)
            if lint: d.rectangle((b[0]-fw-16,b[1]-fw-40,b[2]+fw+16,b[1]-fw),fill=lint,outline=tuple(int(c*.7) for c in lint),width=3)
            if sill: d.rectangle((b[0]-fw-14,b[3]+fw,b[2]+fw+14,b[3]+fw+18),fill=(188,184,174),outline=(110,108,104),width=2); im=stain(im,int(b[0]-20),int(b[2]+20),int(b[3]+fw+18),110,.35)
            if rng.random()<acs: im=ac(im,int(b[0]+20),int(b[3]+fw+22) if b[3]+fw+96<y+512 else int(b[1]+(b[3]-b[1])*.68))
    add(im,m,name)
brick=load('Bricks029_Color.jpg',crop=.75); brick=np.tile(np.asarray(toim(brick).resize((512,512),Image.LANCZOS)).astype(np.float32)/255,(2,2,1)); bl=desat(brick,.55); bl=norm(bl,.62)*(.75+.5*n1)
pl=norm(desat(load('Plaster002_Color.jpg'),.6),.78)*(.80+.36*n1)
con=norm(desat(load('Concrete034_Color.jpg'),.4),.62)*(.78+.44*n1)
sto=norm(load('Bricks008_Color.jpg'),.62)*(.85+.3*n1)
facade(bl,(140,90,372,410),(1,2),(226,222,212),12,lint=(190,182,168),acs=.4,name='brick')
facade(pl,(110,110,402,390),(2,1),(236,234,228),12,acs=.6,name='plaster')
# 10,11 curtain wall
def curtain(cols,rows,tint,fr,fw,name,sp=None):
    im=Image.new('RGB',(S,S),fr); m=Image.new('L',(S,S),0); cw,ch=S//cols,S//rows
    for j in range(rows):
        for i in range(cols):
            x0,y0,x1,y1=i*cw+fw,j*ch+fw,(i+1)*cw-fw,(j+1)*ch-fw; h,w=y1-y0,x1-x0
            yy=np.linspace(0,1,h)[:,None,None]; xx=np.linspace(0,1,w)[None,:,None]
            t=np.array(tint)*rng.uniform(.82,1.12); g=t*(1.05-.5*yy)*(1+.10*np.sin((xx+yy)*5+rng.random()*6)); g=np.broadcast_to(g,(h,w,3)).copy(); mk=.95
            if sp and j%sp==sp-1: g=np.array(tint)*.6*np.ones((h,w,1)); mk=0
            elif rng.random()<.25: g[:int(h*rng.uniform(.3,.8))]*=.72
            im.paste(toim(g),(x0,y0)); m.paste(int(255*mk),(x0,y0,x1,y1))
    d=ImageDraw.Draw(im)
    for i in range(cols): d.line((i*cw+fw,0,i*cw+fw,S),fill=tuple(int(min(255,c*1.5)) for c in fr),width=2)
    add(im,m,name)
curtain(6,6,(.34,.46,.55),(52,58,64),5,'glassblue',3)
curtain(4,8,(.20,.23,.26),(120,116,108),9,'glassdark',2)
# 12 office strips
im=toim(con); m=Image.new('L',(S,S),0)
for j in range(2):
    im=shade(im,(0,j*512+110,S,j*512+400),.5,10)
    for i in range(6): 
        x=i*171; glass(im,m,(x+6,j*512+120,x+163,j*512+385),mull=(1,1),frame=(60,62,66),fw=5)
    im=stain(im,0,S,j*512+395,112,.4)
add(im,m,'strips')
facade(sto,(150,70,362,430),(2,3),(96,74,56),14,lint=(200,192,176),acs=.1,name='stone')
# 14 balcony hotel
im=toim(pl*1.04); m=Image.new('L',(S,S),0)
for j in range(2):
    for i in range(2):
        x,y=i*512,j*512; im=shade(im,(x+30,y+30,x+482,y+420),.55,14)
        glass(im,m,(x+90,y+60,x+422,y+420),mull=(3,1),frame=(240,240,238),fw=10)
        d=ImageDraw.Draw(im); 
        # rail
        for k in range(x+24,x+490,16): d.line((k,y+318,k,y+440),fill=(228,228,226),width=5); d.line((k+3,y+318,k+3,y+440),fill=(120,120,120),width=1)
        dm=ImageDraw.Draw(m)
        for k in range(x+24,x+490,16): dm.line((k,y+318,k,y+440),fill=0,width=5)
        d.rectangle((x+18,y+308,x+494,y+322),fill=(236,236,234),outline=(140,140,140)); d.rectangle((x+8,y+436,x+504,y+470),fill=(214,212,206),outline=(130,128,124),width=2); dm.rectangle((x+8,y+308,x+504,y+322),fill=0)
        im=shade(im,(x+8,y+474,x+504,y+494),.55,8)
add(im,m,'balcony')
facade(con*.98,(60,80,452,432),(3,2),(70,72,76),10,sill=False,acs=.35,band=(40,(150,148,144)),name='brutal')
# 16 corrugated
xx=np.arange(S)[None,:,None]; cor=(.80+.16*np.sin(xx/S*2*np.pi*20))*(.78+.4*n1); im=toim(np.broadcast_to(cor,(S,S,1))*np.array([.82,.84,.86])); m=Image.new('L',(S,S),0)
for k in range(7): q=random.randrange(0,900); im=stain(im,q,q+random.randrange(40,110),random.randrange(0,400),500,.26)
d=ImageDraw.Draw(im)
for y in (0,512): d.rectangle((0,y,S,y+10),fill=(120,122,124))
for i in range(2): glass(im,m,(i*512+90,90,i*512+420,230),mull=(4,1),frame=(110,112,114),fw=8,cur=False)
add(im,m,'warehouse')
b2=np.roll(brick,300,0); facade(norm(desat(b2,.35),.55)*(.7+.6*n1),(70,100,230,420),(1,2),(60,58,56),12,lint=(170,160,146),acs=.0,name='brickdark')
# fix 17: add second window & fire escape on column 1
im=L[-1].resize((S,S));m=M[-1].resize((S,S))
for j in range(2):
    for i in range(2): glass(im,m,(i*512+290,j*512+100,i*512+450,j*512+420),mull=(1,2),frame=(60,58,56),fw=12)
    d=ImageDraw.Draw(im); y=j*512+440
    d.rectangle((520,y,1010,y+12),fill=(34,34,36))
    for k in range(524,1010,22): d.line((k,y-90,k,y),fill=(34,34,36),width=4)
    d.rectangle((520,y-94,1010,y-86),fill=(34,34,36))
    for k in range(16): d.line((560+k*26,y-k*26-10,600+k*26,y-k*26-10),fill=(40,40,42),width=5)
L[-1]=im.resize((O,O),Image.LANCZOS);M[-1]=m.resize((O,O),Image.LANCZOS)
# ground floors 18..23  (tile: 8m x 4.2m)
def shop(base,aw,door,seed,frame=(48,48,52)):
    im=toim(base); m=Image.new('L',(S,S),0); d=ImageDraw.Draw(im); im=shade(im,(20,200,S-20,S-60),.5,16)
    for a,b in ((40,350),(520,984)):
        glass(im,m,(a+10,280,b-10,860),mull=(2 if b-a>400 else 1,1),frame=frame,fw=12,cur=False)
        # goods
        d=ImageDraw.Draw(im)
        for k in range(14):
            x=random.randrange(a+24,b-60); h=random.randrange(40,190); c=tuple(random.randrange(60,190) for _ in range(3)); d.rectangle((x,850-h,x+random.randrange(18,46),850),fill=tuple(int(v*.6) for v in c))
        for sy in (560,700): d.line((a+14,sy,b-14,sy),fill=(70,66,60),width=5)
    glass(im,m,(372,290,498,900),mull=(1,1),frame=door,fw=12,cur=False); d=ImageDraw.Draw(im); d.rectangle((480,600,488,680),fill=(200,200,196))
    d.rectangle((0,900,S,S),fill=tuple(int(v*.6) for v in (150,146,140))); d.rectangle((372,900,498,S),fill=(60,58,56))
    d.rectangle((0,40,S,210),fill=(40,40,44),outline=(20,20,22),width=6)
    if aw:
        im=shade(im,(0,330,S,372),.45,14); d=ImageDraw.Draw(im)
        for k in range(16): d.polygon([(k*64,205),(k*64+64,205),(k*64+64,330),(k*64,330)],fill=aw[k%2]); d.ellipse((k*64,312,k*64+64,348),fill=aw[k%2])
        ImageDraw.Draw(m).rectangle((0,205,S,348),fill=0)
    return im,m
im,m=shop(bl,((170,40,38),(232,226,214)),(60,40,30),1); add(im,m,'shopA')
im,m=shop(con,None,(30,30,32),2,(32,34,38)); add(im,m,'shopB')
curtain(4,2,(.26,.32,.36),(140,138,132),10,'lobby')
def shutter(base,graf,name):
    im=toim(base); im=shade(im,(60,170,964,1000),.5,18); d=ImageDraw.Draw(im)
    for (a,b) in ((70,480),(540,954)):
        for y in range(190,1000,18): d.rectangle((a,y,b,y+17),fill=(142+((y//18)%2)*10,)*3); d.line((a,y+16,b,y+16),fill=(92,92,94),width=3)
        d.rectangle((a-8,170,b+8,196),fill=(90,90,92))
    if graf:
        f=ImageFont.truetype(BF,190)
        for t,x,y,c in (('NOVA',90,430,(210,60,130)),('KBR4',560,520,(40,170,190))):
            g=Image.new('RGBA',(S,S),(0,0,0,0)); gd=ImageDraw.Draw(g); gd.text((x,y),t,font=f,fill=c+(235,),stroke_width=12,stroke_fill=(20,20,26,240)); g=g.rotate(random.uniform(-6,6),center=(x+180,y+90)); im=Image.composite(g.convert('RGB'),im,g.split()[3])
    add(im,None,name)
import subprocess
BF=subprocess.run(['fc-match','-f','%{file}','sans:bold'],capture_output=True,text=True).stdout; print(BF)
shutter(con*.95,True,'shutter'); 
im,m=shop(pl,((28,74,110),(226,230,232)),(200,200,200),3,(210,210,208)); add(im,m,'shopC')
shutter(bl*.9,False,'garage')
# 24,25 signs: 8 rows each
import glob
FN=[f for f in subprocess.run(['fc-list',':lang=tr:weight=200','file'],capture_output=True,text=True).stdout.replace(': ','').split('\n') if f.strip() and 'Mono' not in f][:12]; print(FN)
FN2=[subprocess.run(['fc-match','-f','%{file}',q],capture_output=True,text=True).stdout for q in ('Archivo Black','Anton','Inter:bold','Fira Sans Black')]; print(FN2)
def signs(rows,name):
    im=Image.new('RGB',(S,S)); d=ImageDraw.Draw(im); m=Image.new('L',(S,S),0); dm=ImageDraw.Draw(m)
    for i,(t,bg,fg) in enumerate(rows):
        y=i*128; d.rectangle((0,y,S,y+127),fill=bg,outline=tuple(min(255,int(v*1.6+20)) for v in bg),width=5)
        fp=FN2[i%len(FN2)]; sz=92; f=ImageFont.truetype(fp,sz)
        while d.textlength(t,font=f)>S-70: sz-=4; f=ImageFont.truetype(fp,sz)
        w=d.textlength(t,font=f); g=Image.new('L',(S,S),0); ImageDraw.Draw(g).text(((S-w)/2,y+64),t,font=f,fill=255,anchor='lm'); gl=g.filter(ImageFilter.GaussianBlur(12)); gl=ImageChops.multiply(gl,Image.new('L',(S,S),150)); bx=Image.new('L',(S,S),0); bx.paste(gl.crop((0,y+3,S,y+125)),(0,y+3))
        im.paste(Image.new('RGB',(S,S),fg),(0,0),bx); im.paste(Image.new('RGB',(S,S),fg),(0,0),g); d=ImageDraw.Draw(im)
        m=ImageChops.lighter(m,ImageChops.lighter(g,bx)); 
    m=ImageChops.lighter(m,Image.new('L',(S,S),70)); add(im,m,name)
signs([('MAVİ NOKTA BAR',(12,16,40),(80,190,255)),('ECZANE',(10,60,30),(210,255,220)),('PİZZA RONİ',(120,20,16),(255,230,170)),('OTEL PALMİYE',(16,40,44),(120,255,220)),('SİLAH & AV',(36,30,22),(255,190,70)),('BOYA KAPORTA',(20,20,60),(255,220,60)),('GAZİNO ROYAL',(60,8,30),(255,90,170)),('MARKET 24',(20,70,120),(255,255,255))],'signs1')
signs([('DİSKO 90',(24,8,44),(220,100,255)),('REHİNCİ',(70,56,10),(255,235,130)),('ÇAMAŞIRHANE',(220,230,236),(20,90,160)),('KAHVE DURAĞI',(50,32,22),(255,226,190)),('BERBER NURİ',(150,24,24),(255,255,255)),('NOVA BANK',(12,34,70),(230,240,255)),('OTO YEDEK',(40,42,46),(255,140,40)),('HASTANE',(236,236,236),(200,24,30))],'signs2')
# 26 billboards 2x2
im=Image.new('RGB',(S,S)); 
def grad(a,b,w=512,h=512): y=np.linspace(0,1,h)[:,None,None]; return toim(np.broadcast_to(np.array(a)/255*(1-y)+np.array(b)/255*y,(h,w,3)))
ads=[((240,60,30),(250,190,40),'NOVA KOLA','İçtikçe serinlersin'),((14,18,40),(70,40,120),'YILDIRIM GT','Ayağını yerden keser'),((10,90,110),(20,200,190),'RADYO NOVA 99.9','Şehir hiç susmaz'),((250,220,120),(240,120,90),'ŞEFTALİ SİGORTA','Çarpan bizden değil')]
for i,(a,b,t,s) in enumerate(ads):
    p=grad(a,b); d=ImageDraw.Draw(p); 
    if i==0: d.ellipse((330,130,470,270),fill=(255,240,200)); [d.ellipse((random.randrange(300,500),random.randrange(200,500),)*1+(0,0)) if 0 else None]; d.rounded_rectangle((60,170,150,430),18,fill=(180,16,20),outline=(255,255,255),width=5); d.rectangle((60,260,150,330),fill=(255,255,255))
    if i==1: d.polygon([(40,400),(120,330),(230,300),(340,310),(470,360),(480,410),(40,420)],fill=(230,230,240)); d.polygon([(160,330),(230,305),(320,315),(350,345)],fill=(20,24,40)); [d.ellipse((x,380,x+66,446),fill=(16,16,20),outline=(160,160,170),width=8) for x in (90,360)]
    if i==2: [d.arc((256-r,300-r,256+r,300+r),200,340,fill=(255,255,255),width=12) for r in (50,90,130,170)]; d.ellipse((236,280,276,320),fill=(255,255,255))
    if i==3: d.ellipse((170,190,350,370),fill=(255,150,90)); d.chord((190,190,370,370),270,90,fill=(255,120,80)); d.polygon([(262,190),(330,130),(350,180)],fill=(60,140,60))
    sz=80; f=ImageFont.truetype(BF,sz)
    while d.textlength(t,font=f)>470: sz-=2; f=ImageFont.truetype(BF,sz)
    d.text((256,80),t,font=f,fill=(255,255,255),anchor='mm',stroke_width=5,stroke_fill=(20,20,30)); d.text((256,474),s,font=ImageFont.truetype(BF,38),fill=(255,255,255),anchor='mm',stroke_width=3,stroke_fill=(20,20,30))
    im.paste(p,((i%2)*512,(i//2)*512))
add(im,np.full((S,S),.55,np.float32),'ads')
# 27 container
xx=np.arange(S)[None,:,None]; c=np.where(np.sin(xx/S*2*np.pi*14)>0,.86,.66)*(.8+.35*n1); im=toim(np.broadcast_to(c,(S,S,1))*np.ones(3)); d=ImageDraw.Draw(im)
for y in (0,S-40): d.rectangle((0,y,S,y+40),fill=(150,150,150),outline=(90,90,90),width=4)
for k in range(9): q=random.randrange(0,900); im=stain(im,q,q+random.randrange(30,110),random.randrange(0,300),600,.26)
add(im,None,'container')
add(norm(desat(load('Metal002_Color.jpg'),.7),.6)*(.85+.3*n1),name='metal')
add(norm(load('ThatchedRoof001A_Color.jpg'),.5)*(.8+.4*n1),name='wood')
# 30 crosswalk stripes / arrows : left half zebra ; 
add(norm(load('RoofingTiles010_Color.jpg'),.5)*np.array([1.15,.72,.55])*(.8+.4*n1),name='rooftile')
im=Image.new('RGB',(S,S),(30,30,32)); d=ImageDraw.Draw(im)
for k in range(-8,16): d.polygon([(k*128,0),(k*128+64,0),(k*128+64+S,S),(k*128+S,S)],fill=(232,184,20))
add(ImageChops.multiply(im,toim(np.broadcast_to(.7+.5*n1,(S,S,3)))),name='hazard')
assert len(L)==32,len(L)
sh=Image.new('RGB',(8*O,4*O));mh=Image.new('L',(8*O,4*O))
for i in range(32): sh.paste(L[i],((i%8)*O,(i//8)*O)); mh.paste(M[i],((i%8)*O,(i//8)*O))
V='/home/claude/oyun/varlik/'
np.savez('/home/claude/dl/out/kat.npz',c=np.stack([np.asarray(i) for i in L]),m=np.stack([np.asarray(i) for i in M]))
sh.save(V+'sehir.jpg',quality=84,subsampling=0); mh.resize((2048,1024),Image.LANCZOS).save(V+'sehir_m.jpg',quality=85); sh.resize((2048,1024)).save('/home/claude/dl/sheet2.png')
# foliage 1024x512: leaf cluster A,B (512x384), palm frond
W,H=1024,512; f=Image.new('RGBA',(W*2,H*2),(50,80,30,0)); d=ImageDraw.Draw(f)
def leaf(x,y,a,l,w,c): 
    ca,sa=math.cos(a),math.sin(a); pts=[(0,0),(l*.3,w),(l*.7,w*.7),(l,0),(l*.7,-w*.7),(l*.3,-w)]; d.polygon([(x+p*ca-q*sa,y+p*sa+q*ca) for p,q in pts],fill=c+(255,)); d.line((x,y,x+l*ca*.9,y+l*sa*.9),fill=tuple(int(v*.75) for v in c)+(255,),width=2)
for gx,base in ((0,(86,122,44)),(1024,(62,104,40))):
    for k in range(2600):
        r=random.random()**.55*440; a=random.random()*6.283; lob=1+.16*math.sin(a*5+gx)+.1*math.sin(a*9); x=gx+512+r*lob*math.cos(a)*.98; y=360+r*lob*.72*math.sin(a)
        if not(gx+30<x<gx+990 and 20<y<700): continue
        t=.45+.75*(k/2600)*(1.15-(y-40)/900); c=tuple(int(min(255,v*t*random.uniform(.8,1.2))) for v in base); leaf(x,y,random.random()*6.28,random.uniform(26,44),random.uniform(7,12),c)
y0=880; d.line((10,y0,2030,y0),fill=(96,104,50,255),width=9)
for k in range(150):
    x=40+k*13; l=(1-(k/150)**2.2)*118+14; 
    for s in(1,-1): a=s*(1.05-.35*k/150); c=tuple(int(v*random.uniform(.75,1.25)) for v in (76,112,42)); leaf(x,y0,a,l,5.5,c)
f=f.resize((W,H),Image.LANCZOS); a=np.array(f); 
rgb=Image.fromarray(a[...,:3]); al=a[...,3:4]/255.; bl2=np.asarray(Image.fromarray((a[...,:3]*al).astype(np.uint8)).filter(ImageFilter.GaussianBlur(8))).astype(float)/np.maximum(np.asarray(f.split()[3].filter(ImageFilter.GaussianBlur(8))).astype(float)[...,None]/255,.02); a[...,:3]=np.where(al>.1,a[...,:3],np.clip(bl2,0,255)); Image.fromarray(a).save(V+'yaprak.webp',quality=86,exact=True); Image.fromarray(a).save('/home/claude/dl/leaf.png')
