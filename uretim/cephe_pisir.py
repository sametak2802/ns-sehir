import bpy,sys,math,random,numpy as np,time
D='/home/claude/dl/cep/'; ist=sys.argv[1:]
S=1024; rn=random.Random(3)
def bas():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=44; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=4; c.diffuse_bounces=3; c.use_adaptive_sampling=True
    sc.render.resolution_x=sc.render.resolution_y=S; sc.render.film_transparent=False; sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='PNG'; sc.render.image_settings.color_depth='16'; sc.display_settings.display_device='sRGB'; sc.render.image_settings.color_mode='RGB'
    w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; n=w.node_tree; bg=n.nodes['Background']; tc=n.nodes.new('ShaderNodeTexCoord'); sx=n.nodes.new('ShaderNodeSeparateXYZ'); mr=n.nodes.new('ShaderNodeMapRange'); n.links.new(tc.outputs['Generated'],sx.inputs[0]); n.links.new(sx.outputs['Z'],mr.inputs[0]); mr.inputs[1].default_value=-.2; mr.inputs[2].default_value=.75; mr.inputs[3].default_value=.42; mr.inputs[4].default_value=1.35; n.links.new(mr.outputs[0],bg.inputs['Strength'])
    l=bpy.data.lights.new('g','SUN'); l.energy=1.1; l.angle=math.radians(24); o=bpy.data.objects.new('g',l); o.rotation_euler=(math.radians(52),math.radians(0),math.radians(24)); sc.collection.objects.link(o)
    cam=bpy.data.cameras.new('c'); cam.type='ORTHO'; cam.ortho_scale=S/100; co=bpy.data.objects.new('c',cam); co.location=(S/200,-30,S/200); co.rotation_euler=(math.pi/2,0,0); sc.collection.objects.link(co); sc.camera=co; return sc
MT={}
def mat(ad,r=None,img=None,em=0,ruh=.8):
    if ad in MT and MT[ad].name in bpy.data.materials: return MT[ad]
    m=bpy.data.materials.new(ad); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=ruh; b.inputs['Specular IOR Level'].default_value=0
    if img: t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(D+img); t.image.colorspace_settings.name='sRGB'; n.links.new(t.outputs[0],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*[v**2.2 for v in r],1)
    if em: b.inputs['Emission Color'].default_value=(*[v**2.2 for v in r],1); b.inputs['Emission Strength'].default_value=em
    MT[ad]=m; return m
def ag(V,F,m,cam=0,uv=True):
    me=bpy.data.meshes.new('m'); me.from_pydata(V,[],F); 
    if uv:
        u=me.uv_layers.new(); 
        for l in me.loops: p=me.vertices[l.vertex_index].co; u.data[l.index].uv=((p.x*100+p.y*40)/S,(p.z*100+p.y*40)/S)
    me.materials.append(m); o=bpy.data.objects.new('o',me); o['cam']=cam; bpy.context.scene.collection.objects.link(o); return o
def P(x,y,d): return (x/100,-d,(S-y)/100)   # d dışarı doğru
def kutu(x0,y0,x1,y1,d0,d1,m,cam=0):
    v=[P(x0,y1,d0),P(x1,y1,d0),P(x1,y0,d0),P(x0,y0,d0),P(x0,y1,d1),P(x1,y1,d1),P(x1,y0,d1),P(x0,y0,d1)]; return ag(v,[(4,5,6,7),(0,3,2,1),(0,1,5,4),(2,3,7,6),(1,2,6,5),(0,4,7,3)],m,cam)
def duvar(del_,m,der=.30,ic=None):
    xs=sorted({0,S,*[v for h in del_ for v in (h[0],h[2])]}); ys=sorted({0,S,*[v for h in del_ for v in (h[1],h[3])]}); V=[];F=[]
    def q(*p): V.extend(p); n=len(V); F.append((n-4,n-3,n-2,n-1))
    for i in range(len(xs)-1):
        for j in range(len(ys)-1):
            a,b,c,d=xs[i],ys[j],xs[i+1],ys[j+1]; mx,my=(a+c)/2,(b+d)/2
            if any(h[0]<mx<h[2] and h[1]<my<h[3] for h in del_): continue
            q(P(a,d,0),P(c,d,0),P(c,b,0),P(a,b,0))
    for x0,y0,x1,y1 in del_: q(P(x0,y0,0),P(x0,y1,0),P(x0,y1,-der),P(x0,y0,-der)); q(P(x1,y1,0),P(x1,y0,0),P(x1,y0,-der),P(x1,y1,-der)); q(P(x1,y0,0),P(x0,y0,0),P(x0,y0,-der),P(x1,y0,-der)); q(P(x0,y1,0),P(x1,y1,0),P(x1,y1,-der),P(x0,y1,-der))
    ag(V,F,m)
def oda(b,der,no,isik=0,renk=None): # pencerenin arkası: loş oda
    x0,y0,x1,y1=b; e=60; r=renk or rn.choice([(.52,.47,.42),(.45,.47,.50),(.55,.50,.40),(.42,.40,.42)]); m=mat('oda%d'%no,r); V=[P(x0-e,y0-e*.6,-der),P(x1+e,y0-e*.6,-der),P(x1+e,y1+e*.6,-der),P(x0-e,y1+e*.6,-der)]; B=[P(x0-e*.4,y0-20,-der-2.6),P(x1+e*.4,y0-20,-der-2.6),P(x1+e*.4,y1+20,-der-2.6),P(x0-e*.4,y1+20,-der-2.6)]
    ag(V+B,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m,1)
def perde(x0,x1,y0,y1,d,r,no,dal=11):
    n=max(8,int((x1-x0)/3)); V=[];F=[]; f=rn.random()*6
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; g=math.sin((x-x0)/dal*2.2+f)*.05+math.sin((x-x0)/dal*.9+f*2)*.03; V+=[P(x,y0,d+g*.6),P(x+math.sin(i)*.6,y1,d+g)]
    for i in range(n): F.append((2*i,2*i+2,2*i+3,2*i+1))
    ag(V,F,mat('perde%d'%no,r),1)
def jaluzi(x0,x1,y0,y1,d,r,no):
    y=y0
    while y<y1: 
        V=[P(x0,y,d-.03),P(x1,y,d-.03),P(x1,y+8,d+.05),P(x0,y+8,d+.05)]; ag(V,[(0,1,2,3)],mat('jal%d'%no,r),1); y+=9
def pencere(b,mull,cer,fw,der=.30,no=0,ic='rast',alt=None):
    x0,y0,x1,y1=b; m=mat('cer'+str(cer),cer,ruh=.5); d0,d1=-der-.05,-der+.09
    for a in ((x0,y0,x1,y0+fw),(x0,y1-fw,x1,y1),(x0,y0+fw,x0+fw,y1-fw),(x1-fw,y0+fw,x1,y1-fw)): kutu(*a,d0,d1,m)
    f2=max(5,fw*.62)
    for i in range(1,mull[0]): x=x0+(x1-x0)*i/mull[0]; kutu(x-f2/2-1,y0,x+f2/2+1,y1,d0,d1-.03,m)
    for i in range(1,mull[1]): y=y0+(y1-y0)*i/mull[1]; kutu(x0,y-f2/2-1,x1,y+f2/2+1,d0,d1-.01,m)
    oda(b,der+.12,no); w=x1-x0; h=y1-y0; r=rn.random()
    if ic=='rast':
        pr=rn.choice([(.86,.83,.76),(.80,.76,.68),(.88,.87,.84),(.62,.66,.68),(.78,.62,.50)])
        if r<.62: k=rn.uniform(.16,.40); perde(x0,x0+w*k,y0,y1,-der-.28,pr,no); perde(x1-w*rn.uniform(.16,.40),x1,y0,y1,-der-.28,pr,no)
        elif r<.86: jaluzi(x0+4,x1-4,y0+6,y0+h*rn.uniform(.25,.75),-der-.20,(.86,.85,.80),no)
        else: perde(x0,x1,y0,y1,-der-.30,pr,no,15)
        if rn.random()<.35: x=rn.uniform(x0+20,x1-20); kutu(x-14,y1-fw-34,x+14,y1-fw,-der-.55,-der-.25,mat('saksi',(.62,.36,.26)),1); [kutu(x+rn.uniform(-26,14),y1-fw-34-rn.uniform(20,62),x+rn.uniform(-6,26),y1-fw-30,-der-.5,-der-.3,mat('yap%d'%(i%2),((.22,.36,.16),(.30,.44,.20))[i%2]),1) for i in range(5)]
def klima(x,y):
    g=mat('klima',(.86,.85,.82)); kutu(x,y,x+92,y+62,0,.42,g); kutu(x+30,y+5,x+86,y+57,.40,.425,mat('kara',(.20,.20,.20)))
    for i in range(7): kutu(x+30,y+7+i*8,x+86,y+10+i*8,.42,.45,g)
    kutu(x+6,y+66,x+12,y+82,0,.30,mat('demir',(.45,.45,.45))); kutu(x+78,y+66,x+84,y+82,0,.30,mat('demir',(.45,.45,.45))); kutu(x+14,y+62,x+17,y+150,0,.05,mat('boru',(.75,.74,.72)))
def cek(ad):
    sc=bpy.context.scene; t=time.time(); sc.render.filepath=D+ad+'.png'; bpy.ops.render.render(write_still=True)
    ak=mat('AK',(1,1,1)); 
    def em(ad,v): m=bpy.data.materials.new(ad); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); b.inputs['Emission Color'].default_value=(v,v,v,1); b.inputs['Emission Strength'].default_value=1; return m
    A,B=em('m1',1),em('m0',0)
    for o in sc.objects:
        if o.type=='MESH': o.data.materials.clear(); o.data.materials.append(A if o['cam'] else B)
    for o in list(sc.objects):
        if o.type=='LIGHT': bpy.data.objects.remove(o)
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0; 
    for l in list(sc.world.node_tree.links): sc.world.node_tree.links.remove(l)
    sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value=0; sc.cycles.samples=8; sc.cycles.use_denoising=False; sc.render.filepath=D+ad+'_m.png'; bpy.ops.render.render(write_still=True); print(ad,round(time.time()-t,1),'sn',flush=True)
def izgara(win): return [(i*512+win[0],j*512+win[1],i*512+win[2],j*512+win[3]) for j in range(2) for i in range(2)]
def cephe(ad,img,win,mull,cer,fw,esik=(.80,.78,.73),lento=None,kl=.3,serit=None,der=.30):
    bas(); MT.clear(); W=izgara(win); duvar(W,mat('duvar',img=img),der)
    for k,b in enumerate(W):
        pencere(b,mull,cer,fw,der,k)
        if esik: kutu(b[0]-22,b[3],b[2]+22,b[3]+17,-.1,.22,mat('esik',esik))
        if lento: kutu(b[0]-26,b[1]-46,b[2]+26,b[1]-4,-.02,.13,mat('lento',lento)); kutu(b[0]-32,b[1]-54,b[2]+32,b[1]-44,-.02,.20,mat('lento',lento))
        if rn.random()<kl: x=b[0]+20; y=b[3]+24; klima(x,y if y+68<(k//2+1)*512 else b[3]-96)
    if serit:
        for j in range(2): kutu(0,j*512,S,j*512+serit[0],0,.16,mat('serit',serit[1]))
    cek(ad)
def dukkan(ad,img,tente,cer,no):
    bas(); MT.clear(); V=[(40,268,350,872),(372,278,498,902),(520,268,984,872)]; duvar(V+[],mat('duvar',img=img),.34); kutu(0,902,S,S,0,.10,mat('etek',(.42,.41,.40))); kutu(372,900,498,1000,0,.02,mat('esikk',(.30,.29,.28)))
    for k,b in enumerate(V):
        m=mat('cer',cer,ruh=.5); fw=12; d0,d1=-.40,-.26
        for a in ((b[0],b[1],b[2],b[1]+fw),(b[0],b[3]-fw,b[2],b[3]),(b[0],b[1]+fw,b[0]+fw,b[3]-fw),(b[2]-fw,b[1]+fw,b[2],b[3]-fw)): kutu(*a,d0,d1,m)
        if k==2: x=(b[0]+b[2])/2; kutu(x-5,b[1],x+5,b[3],d0,d1,m)
        if k==1: kutu(478,590,486,690,-.26,-.18,mat('kol',(.85,.85,.82))); kutu(b[0],700,b[2],712,d0,d1,m)
    # iç: tek geniş dükkân, sıcak ışık, raf ve ürünler
    r=[(.70,.60,.46),(.62,.64,.62),(.72,.66,.58)][no%3]; e=30
    A=[P(40-e,240,-.42),P(984+e,240,-.42),P(984+e,905,-.42),P(40-e,905,-.42)]; B=[P(60,275,-5.2),P(964,275,-5.2),P(964,880,-5.2),P(60,880,-5.2)]; ag(A+B,[(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat('ic',r),1)
    for x in (150,300,600,760,900): kutu(x-16,300,x+16,318,-2.6,-2.3,mat('lamba',(1,.86,.62),em=9),1)
    def urun(x0,x1,yt,d,buy=1):
        x=x0
        while x<x1-14:
            g=rn.uniform(14,38)*buy; h=rn.uniform(26,86)*buy; c=rn.choice([(.72,.22,.16),(.85,.62,.20),(.24,.42,.56),(.84,.80,.70),(.26,.46,.28),(.55,.30,.22),(.90,.88,.84),(.80,.45,.18)]); kutu(x,yt-h,min(x+g,x1),yt,d-.3,d,mat('u%d_%d_%d'%tuple(int(v*100) for v in c),c),1); x+=g+rn.uniform(3,14)
    for b in (V[0],V[2]):
        kutu(b[0]+14,b[3]-150,b[2]-14,b[3]-12,-1.5,-.62,mat('tezgah',(.46,.32,.22)),1); urun(b[0]+26,b[2]-26,b[3]-150,-.72,1.25)
        for y in (470,600): kutu(b[0]+10,y,b[2]-10,y+8,-4.9,-4.3,mat('raf',(.52,.40,.28)),1); urun(b[0]+20,b[2]-20,y,-4.35)
    kutu(0,38,S,206,-.1,.20,mat('tab',(.10,.10,.12))); kutu(0,30,S,42,-.1,.27,mat('tabk',(.30,.30,.32)))
    if tente:
        for k in range(16):
            V2=[];F=[]; x0=k*64;x1=x0+64; V2=[P(x0,205,.10),P(x1,205,.10),P(x1,318,.95),P(x0,318,.95)]; F=[(0,1,2,3)]; n=8
            for i in range(n+1): t=i/n; V2.append(P(x0+64*t,318,.96)); V2.append(P(x0+64*t,330+18*math.sin(t*math.pi),.96))
            for i in range(n): a=4+2*i; F.append((a,a+2,a+3,a+1))
            ag(V2,F,mat('t%d'%(k%2),tente[k%2]))
    cek(ad)
if 'tugla' in ist: cephe('k8','tugla.png',(128,78,384,422),(1,2),(.90,.88,.84),12,lento=(.76,.73,.67),kl=.4)
if 'siva' in ist: cephe('k9','siva.png',(98,98,414,402),(2,1),(.94,.93,.90),12,kl=.6)
if 'tas' in ist: cephe('k13','tas.png',(136,56,376,444),(2,3),(.40,.29,.21),13,lento=(.80,.77,.70),kl=.1)
if 'beton' in ist: cephe('k15','beton.png',(50,70,462,442),(3,2),(.26,.27,.29),10,esik=None,serit=(40,(.60,.59,.57)),kl=.35,der=.45)
if 'tuglak' in ist:
    bas(); MT.clear(); W=[(i*512+a,j*512+88,i*512+b,j*512+432) for j in range(2) for i in range(2) for a,b in ((58,242),(278,462))]; duvar(W,mat('duvar',img='tuglak.png'),.3)
    for k,b in enumerate(W): pencere(b,(1,2),(.23,.22,.21),12,.3,k); kutu(b[0]-12,b[3],b[2]+12,b[3]+15,-.1,.2,mat('esik',(.68,.65,.59))); kutu(b[0]-14,b[1]-40,b[2]+14,b[1]-3,-.02,.12,mat('esik',(.68,.65,.59)))
    for j in range(2):
        y=j*512+440; d=mat('dem',(.13,.13,.14)); kutu(520,y,1010,y+12,.1,.95,d); kutu(520,y-94,1010,y-86,.9,.96,d); [kutu(k,y-90,k+4,y,.9,.94,d) for k in range(524,1010,22)]; [kutu(560+k*24,y-k*24-14,598+k*24,y-k*24-8,.35,.8,d) for k in range(16)]
    cek('k17')
if 'serit' in ist:
    bas(); MT.clear(); W=[(0,j*512+112,S,j*512+392) for j in range(2)]; duvar(W,mat('duvar',img='beton.png'),.32); m=mat('cer',(.24,.25,.27),ruh=.5)
    for j in range(2):
        b=W[j]
        for i in range(7): kutu(i*170.67-6,b[1],i*170.67+6,b[3],-.36,-.22,m)
        kutu(0,b[1],S,b[1]+9,-.36,-.20,m); kutu(0,b[3]-9,S,b[3],-.36,-.20,m); kutu(0,b[3],S,b[3]+14,-.1,.14,mat('esik',(.66,.65,.63))); oda((0,b[1],S,b[3]),.5,j,renk=(.50,.50,.52))
        for i in range(6):
            x=i*170.67; r=rn.random()
            if r<.55: jaluzi(x+7,x+163,b[1]+8,b[1]+rn.uniform(50,240),-.5,(.84,.83,.80),j)
            elif r<.8: perde(x+7,x+60,b[1],b[3],-.55,(.80,.78,.72),j)
            kutu(x+rn.uniform(20,60),b[3]-rn.uniform(60,110),x+rn.uniform(90,150),b[3],-1.6,-1.0,mat('mas%d'%(i%3),((.40,.30,.22),(.30,.32,.36),(.55,.52,.46))[i%3]),1)
    cek('k12')
if 'balkon' in ist:
    bas(); MT.clear(); W=[(i*512+80,j*512+50,i*512+432,j*512+438) for j in range(2) for i in range(2)]; duvar(W,mat('duvar',img='siva.png'),.34)
    for k,b in enumerate(W):
        pencere(b,(3,1),(.92,.92,.91),11,.34,k); x,y=(k%2)*512,(k//2)*512; r=mat('kor',(.93,.93,.92),ruh=.4); kutu(x+8,y+436,x+504,y+468,0,1.05,mat('dos',(.86,.85,.82))); kutu(x+18,y+306,x+494,y+318,.92,1.0,r)
        for q in range(x+24,x+490,15): kutu(q,y+318,q+4,y+437,.94,.98,r)
        if rn.random()<.6: a=rn.uniform(x+60,x+380); kutu(a,y+380,a+44,y+437,.3,.7,mat('sak',(.70,.42,.30))); [kutu(a+rn.uniform(-16,20),y+rn.uniform(330,372),a+rn.uniform(26,58),y+384,.3,.7,mat('yes%d'%(i%2),((.24,.38,.17),(.33,.47,.22))[i%2])) for i in range(6)]
    cek('k14')
if 'dukA' in ist: dukkan('k18','tugla.png',((.70,.17,.15),(.93,.90,.84)),(.24,.17,.13),0)
if 'dukB' in ist: dukkan('k19','beton.png',None,(.14,.15,.17),1)
if 'dukC' in ist: dukkan('k22','siva.png',((.12,.32,.46),(.93,.94,.94)),(.85,.85,.84),2)
if 'lobi' in ist:
    bas(); MT.clear(); V=[(i*256+8,b0,i*256+248,b1) for i in range(4) for b0,b1 in ((20,318),(338,1004))]; duvar(V,mat('cerc',(.80,.80,.78),ruh=.4),.16); e=60
    A=[P(-e,-10,-.2),P(S+e,-10,-.2),P(S+e,1010,-.2),P(-e,1010,-.2)]; B=[P(40,60,-7),P(984,60,-7),P(984,960,-7),P(40,960,-7)]; ag(A+B,[(4,5,6,7)],mat('arka',(.86,.72,.56)),1); ag(A+B,[(0,1,5,4)],mat('tavan',(.95,.92,.86)),1); ag(A+B,[(2,3,7,6)],mat('zem',(.78,.70,.62)),1); ag(A+B,[(1,2,6,5),(3,0,4,7)],mat('yanw',(.80,.70,.58)),1)
    for x in (140,390,640,890): kutu(x-26,150,x+26,186,-3.6,-3.1,mat('lamba',(1,.84,.58),em=11),1); kutu(x-2,0,x+2,150,-3.4,-3.3,mat('ip',(.3,.3,.3)),1)
    kutu(330,700,700,960,-5.6,-5.0,mat('rec',(.42,.26,.17)),1); kutu(320,684,710,704,-5.8,-4.9,mat('mer',(.92,.90,.86)),1); kutu(400,380,630,560,-6.95,-6.85,mat('tab',(.16,.44,.46)),1); kutu(420,400,610,540,-6.86,-6.8,mat('tab2',(.95,.62,.42)),1)
    for x0,x1,r in ((40,270,(.88,.50,.40)),(760,985,(.28,.56,.56))): kutu(x0,820,x1,930,-2.6,-1.7,mat('kol%d'%x0,r),1); kutu(x0,730,x1,830,-2.8,-2.5,mat('kol%d'%x0,r),1); kutu(x0,780,x0+24,930,-2.6,-1.6,mat('kol%d'%x0,r),1); kutu(x1-24,780,x1,930,-2.6,-1.6,mat('kol%d'%x0,r),1)
    for x in (300,735):
        kutu(x-26,860,x+26,960,-2.2,-1.7,mat('sak',(.90,.88,.84)),1)
        for i in range(26): a=rn.uniform(-1.2,1.2); l=rn.uniform(90,230); X=x+math.sin(a)*l; Z=860-math.cos(a)*l; V2=[P(x-5,866,-1.95),P(x+5,866,-1.95),P(X+14,Z+20,-1.95+rn.uniform(-.5,.5)),P(X-14,Z+6,-1.95+rn.uniform(-.5,.5))]; ag(V2,[(0,1,2,3)],mat('yp%d'%(i%3),((.20,.36,.15),(.28,.46,.20),(.16,.30,.14))[i%3]),1)
    cek('k20')
