# dükkân içleri: ortadaki kameradan tek kare; oyunda "iç mekân izdüşümü" ile derinlikli gösterilir
import bpy,bmesh,sys,math,random,time
from mathutils import Vector as V3
OUT='/home/claude/dl/vit/'; W,D,FF=8.0,5.0,.55; DC=D*FF/(1-FF); RX,RY=1024,400
R=random.Random(7); PI=math.pi; M={}; ME={}
def bas(H,ortam=.18):
    global HH; HH=H; bpy.ops.wm.read_factory_settings(use_empty=True); M.clear(); ME.clear(); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.device='CPU'; c.samples=72; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=5; c.caustics_reflective=c.caustics_refractive=False
    sc.render.resolution_x,sc.render.resolution_y=RX,RY; sc.render.pixel_aspect_y=(H/RY)/(W/RX) if H/RY>W/RX else 1; sc.render.pixel_aspect_x=1 if H/RY>W/RX else (W/RX)/(H/RY)
    sc.view_settings.view_transform='Raw'; sc.render.image_settings.file_format='OPEN_EXR'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.75,.88,1,1); w.node_tree.nodes['Background'].inputs[1].default_value=ortam*2.2
    cam=bpy.data.cameras.new('c'); cam.sensor_fit='HORIZONTAL'; cam.angle=2*math.atan(W/2/DC); cam.clip_start=.01; o=bpy.data.objects.new('c',cam); o.location=(0,-DC,H/2); o.rotation_euler=(PI/2,0,0); sc.collection.objects.link(o); sc.camera=o; cam.clip_start=DC+.02
def mat(ad,r=(.8,.8,.8),ruh=.6,met=0,em=0,tur=None,r2=None,olc=1.,cam=0):
    if ad in M: return M[ad]
    m=bpy.data.materials.new(ad); m.use_nodes=True; n=m.node_tree; b=n.nodes['Principled BSDF']; L=lambda c:(*[v**2.2 for v in c],1); b.inputs['Roughness'].default_value=ruh; b.inputs['Metallic'].default_value=met; b.inputs['Base Color'].default_value=L(r)
    if em: b.inputs['Emission Color'].default_value=L(r); b.inputs['Emission Strength'].default_value=em
    if cam: b.inputs['Transmission Weight'].default_value=.0; b.inputs['Coat Weight'].default_value=1
    N=n.nodes.new; tc=N('ShaderNodeTexCoord'); gp=N('ShaderNodeNewGeometry')
    if tur=='dama': k=N('ShaderNodeTexChecker'); k.inputs['Scale'].default_value=olc; k.inputs[1].default_value=L(r); k.inputs[2].default_value=L(r2); n.links.new(gp.outputs['Position'],k.inputs[0]); n.links.new(k.outputs[0],b.inputs['Base Color'])
    if tur=='ahsap':
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(olc*.35,olc*4,olc*4); w=N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=3; w.inputs['Detail'].default_value=6; cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[1].position=.72; cr.color_ramp.elements[0].color=L([v*.72 for v in r]); cr.color_ramp.elements[1].color=L([min(1,v*1.15) for v in r]); n.links.new(gp.outputs['Position'],mp.inputs[0]); n.links.new(mp.outputs[0],w.inputs[0]); n.links.new(w.outputs[0],cr.inputs[0]); n.links.new(cr.outputs[0],b.inputs['Base Color'])
    if tur=='karo':
        k=N('ShaderNodeTexBrick'); k.offset=0; k.inputs['Scale'].default_value=olc; k.inputs['Mortar Size'].default_value=.018; k.inputs['Brick Width'].default_value=.5; k.inputs['Row Height'].default_value=.5; k.inputs['Color1'].default_value=L(r); k.inputs['Color2'].default_value=L([v*.93 for v in r]); k.inputs['Mortar'].default_value=L(r2 or [v*.6 for v in r]); mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(PI/2,0,0) if olc<0 or ad.endswith('_d') else (0,0,0); n.links.new(gp.outputs['Position'],mp.inputs[0]); n.links.new(mp.outputs[0],k.inputs[0]); n.links.new(k.outputs[0],b.inputs['Base Color']); k.inputs['Scale'].default_value=abs(olc)
    if tur=='urun': # her nesneye ayrı renk, ortada etiket şeridi
        oi=N('ShaderNodeObjectInfo'); cr=N('ShaderNodeValToRGB'); cr.color_ramp.interpolation='CONSTANT'; e=cr.color_ramp.elements; P=r2; e[0].color=L(P[0]); e[0].position=0; e[1].color=L(P[1]); e[1].position=1/len(P)
        for i in range(2,len(P)): q=e.new(i/len(P)); q.color=L(P[i])
        sx=N('ShaderNodeSeparateXYZ'); n.links.new(tc.outputs['Generated'],sx.inputs[0]); n.links.new(oi.outputs['Random'],cr.inputs[0]); ra=N('ShaderNodeValToRGB'); ra.color_ramp.interpolation='CONSTANT'; q=ra.color_ramp.elements; q[0].color=(0,0,0,1); q[1].position=.30; q[1].color=(1,1,1,1); z=q.new(.62); z.color=(0,0,0,1); n.links.new(sx.outputs[2],ra.inputs[0]); mx=N('ShaderNodeMix'); mx.data_type='RGBA'; n.links.new(ra.outputs[0],mx.inputs['Factor']); n.links.new(cr.outputs[0],mx.inputs['A']); hs=N('ShaderNodeHueSaturation'); hs.inputs['Hue'].default_value=.62; hs.inputs['Saturation'].default_value=.55; hs.inputs['Value'].default_value=1.9; n.links.new(cr.outputs[0],hs.inputs['Color']); n.links.new(hs.outputs[0],mx.inputs['B']); n.links.new(mx.outputs['Result'],b.inputs['Base Color'])
    M[ad]=m; return m
RK=[(.80,.16,.12),(.93,.70,.16),(.14,.36,.62),(.90,.88,.82),(.20,.50,.28),(.86,.42,.12),(.30,.18,.12),(.94,.94,.96),(.55,.12,.30),(.12,.55,.60)]
SI=[(.10,.25,.10),(.35,.18,.05),(.06,.10,.08),(.70,.45,.12),(.55,.08,.08),(.80,.80,.75),(.12,.28,.40)]
def ekle(me,m,loc,rot=(0,0,0),sc=(1,1,1)):
    o=bpy.data.objects.new('o',me); o.location=loc; o.rotation_euler=rot; o.scale=sc
    if m: 
        if not me.materials: me.materials.append(m)
        if me.materials[0]!=m: o.material_slots[0].link='OBJECT'; o.material_slots[0].material=m
    bpy.context.scene.collection.objects.link(o); return o
def kutuM(b=.0):
    k=('k',b)
    if k in ME: return ME[k]
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1)
    if b: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=b,segments=2,affect='EDGES')
    me=bpy.data.meshes.new('kt'); bm.to_mesh(me); ME[k]=me; return me
def K(x0,y0,z0,x1,y1,z1,m,b=.0,rz=0): return ekle(kutuM(b),m,((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(0,0,rz),(x1-x0,y1-y0,z1-z0))
def torna(ad,pr,n=20):
    if ad in ME: return ME[ad]
    v=[];f=[]
    for r,z in pr:
        for i in range(n): a=i/n*2*PI; v.append((r*math.cos(a),r*math.sin(a),z))
    for j in range(len(pr)-1):
        for i in range(n): f.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    f.append(tuple(range(n))[::-1]); f.append(tuple((len(pr)-1)*n+i for i in range(n))); me=bpy.data.meshes.new(ad); me.from_pydata(v,[],f); me.update()
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    ME[ad]=me; return me
SISE=[(.038,0),(.040,.02),(.040,.19),(.030,.235),(.014,.27),(.013,.33),(.016,.335),(.016,.35)]; KUTU=[(.032,0),(.035,.01),(.035,.11),(.030,.12)]; KAVANOZ=[(.045,0),(.05,.01),(.05,.11),(.04,.125),(.043,.127),(.043,.15)]; BARDAK=[(.030,0),(.036,.11)]
def sil(x,y,z,r,h,m,rot=(0,0,0),n=20): return ekle(torna('s%d'%n,[(1,0),(1,1)],n),m,(x,y,z),rot,(r,r,h))
def lamba(x,y,z,g=60,r=(1,.80,.55),b=.25): l=bpy.data.lights.new('l','AREA'); l.energy=g; l.size=b; l.color=r; o=bpy.data.objects.new('l',l); o.location=(x,y,z); bpy.context.scene.collection.objects.link(o); return o
def sarkit(x,y,z,r=.2,m=None,g=45,renk=(1,.78,.50)):
    ekle(torna('abajur',[(.10,.16),(.16,.14),(.95,-.42),(1,-.44),(.93,-.42),(.12,.10)],24),m or mat('abj',(.10,.10,.11),.4),(x,y,z),(0,0,0),(r,r,r)); sil(x,y,z+.02,.006,HH-z,mat('kara',(.05,.05,.05))); ekle(torna('ampul',[(.02,.06),(.30,-.05),(.34,-.22),(.18,-.38),(.02,-.42)],16),mat('amp',(1,.86,.62),em=16),(x,y,z-.02),(0,0,0),(r*.8,r*.8,r*.8)); lamba(x,y,z-r*.5,g,renk,.16)
def oda(yer,duv,tav,sup=None):
    e=.02; H=HH; h=W/2
    K(-h,0,-.1,h,D,0,yer); K(-h,D,0,h,D+.1,H,duv); K(-h-.1,0,0,-h,D,H,duv); K(h,0,0,h+.1,D,H,duv); K(-h,0,H,h,D,H+.1,tav)
    if sup: K(-h,D-.03,0,h,D,.12,sup); K(-h,0,0,-h+.03,D,.12,sup); K(h-.03,0,0,h,D,.12,sup)
def panel(x,y,g=70,r=(1,.97,.92),w=1.2,d=.3): K(x-w/2,y-d/2,HH-.03,x+w/2,y+d/2,HH-.005,mat('pan',(1,.98,.94),em=7)); o=lamba(x,y,HH-.06,g,r,w); o.data.shape='RECTANGLE'; o.data.size_y=d
def dizi(x0,x1,y,z,tur='karisik',ara=1.0,der=1,pal=None):
    x=x0
    while x<x1-.06:
        t=R.choice(['kutu','kutu','teneke','kavanoz','sise']) if tur=='karisik' else tur; n=R.randint(2,5); s=R.uniform(.9,1.25)
        for i in range(n):
            if x>x1-.06: break
            for d in range(der):
                yy=y+d*.10
                if t=='kutu': w,h=.13*s,.24*s; K(x,yy-.05,z,x+w*.94,yy+.05,z+h,mat('urun',tur='urun',r2=pal or RK,ruh=.45),.03)
                else:
                    pr,w,nm={'teneke':(KUTU,.085,'tn'),'kavanoz':(KAVANOZ,.115,'kv'),'sise':(SISE,.095,'ss')}[t]; w*=s; ekle(torna(nm,pr,14),mat('sise',tur='urun',r2=SI,ruh=.12) if t=='sise' else mat('urun',tur='urun',r2=pal or RK,ruh=.45),(x+w/2,yy,z),(0,0,R.random()*6),(s,s,s*R.uniform(.95,1.1)))
            x+=w
        x+=R.uniform(.01,.10)*ara
def raf(x0,x1,y,z0,z1,n,m,der=.32,tur='karisik',pal=None,arka=1):
    K(x0-.03,y-der,z0,x0,y,z1,m); K(x1,y-der,z0,x1+.03,y,z1,m)
    if arka: K(x0,y-.02,z0,x1,y,z1,m)
    for i in range(n+1):
        z=z0+(z1-z0)*i/n; K(x0,y-der,z-.025,x1,y,z,m)
        if i<n: dizi(x0+.03,x1-.03,y-der+.09,z,tur if isinstance(tur,str) else tur[i%len(tur)],der=2 if der>.3 else 1,pal=pal)
def tabure(x,y,h=.75,m=None): sil(x,y,h,.18,.07,m or mat('tabured',(.55,.10,.08),.4)); sil(x,y,0,.03,h,mat('krom',(.75,.75,.76),.2,1)); sil(x,y,0,.2,.02,mat('krom')); 
def masa(x,y,m,r=.38,h=.74): sil(x,y,h,r,.035,m,n=28); sil(x,y,0,.035,h,mat('krom',(.75,.75,.76),.2,1)); sil(x,y,0,.24,.02,mat('krom'))
def sandalye(x,y,a,m):
    c,s=math.cos(a),math.sin(a); q=lambda u,v:(x+u*c-v*s,y+u*s+v*c)
    p=q(0,0); ekle(kutuM(.02),m,(*p,.45),(0,0,a),(.40,.40,.05)); p=q(0,.19); ekle(kutuM(.02),m,(*p,.74),(-.12,0,a),(.40,.035,.32))
    for u in(-.17,.17):
        for v in(-.17,.17): p=q(u,v); sil(*p,0,.014,.45,mat('demir',(.12,.12,.13),.4,.6),n=8)
def afis(x,z,w,h,r1,r2,y=None,yan=0):
    y=D-.02 if y is None else y
    if yan: K(yan*(W/2-.02)-.015,x-w/2,z,yan*(W/2-.02)+.015,x+w/2,z+h,mat('cer',(.08,.08,.09))); K(yan*(W/2-.045)-.012,x-w/2+.04,z+.04,yan*(W/2-.045)+.012,x+w/2-.04,z+h-.04,mat('af%s'%(r1,),r1)); return
    K(x-w/2,y-.03,z,x+w/2,y,z+h,mat('cer',(.08,.08,.09))); K(x-w/2+.04,y-.036,z+.04,x+w/2-.04,y-.03,z+h-.04,mat('af%s'%(r1,),r1)); a=R.random()*.4
    sil(x+w*(a-.2),y-.037,z+h*.58,w*.22,.004,mat('af%s'%(r2,),r2),(PI/2,0,0),28); K(x-w*.32,y-.042,z+h*.16,x+w*.32,y-.036,z+h*.22,mat('afy',(.95,.93,.88))); K(x-w*.22,y-.042,z+h*.26,x+w*.22,y-.036,z+h*.30,mat('afy'))
def saksi(x,y,s=1,z=0):
    ekle(torna('saksi',[(.15,0),(.20,.34),(.215,.36),(.18,.36)],20),mat('sk',(.88,.86,.82),.5),(x,y,z),(0,0,0),(s,s,s)); y0=mat('yap',(.13,.36,.15),.45); 
    for i in range(26):
        a=R.random()*2*PI; e=R.uniform(.25,1.0); L=R.uniform(.5,1.0)*s; v=[];f=[]
        for j in range(6): t=j/5; w=.055*s*math.sin(PI*min(1,t*.92+.08)); rr=L*math.sin(e)*t; zz=.34*s+L*math.cos(e)*t-.45*L*t*t*e; c,sn=math.cos(a),math.sin(a); v+=[(rr*c-w*sn,rr*sn+w*c,zz),(rr*c+w*sn,rr*sn-w*c,zz)]
        for j in range(5): f.append((2*j,2*j+1,2*j+3,2*j+2))
        me=bpy.data.meshes.new('y'); me.from_pydata(v,[],f); ekle(me,y0,(x,y,z))
def lastik(x,y,z,r=.31,w=.2,rot=(PI/2,0,0)):
    ekle(torna('las',[(.62,-.5),(.92,-.5),(1,-.36),(1,.36),(.92,.5),(.62,.5),(.58,.3),(.58,-.3),(.62,-.5)],30),mat('lasm',(.055,.055,.06),.75),(x,y,z),rot,(r,r,w)); ekle(torna('jnt',[(.02,.30),(.2,.34),(.24,.24),(.56,.30),(.59,.42),(.59,-.3)],30),mat('krom',(.75,.75,.76),.2,1),(x,y,z),rot,(r,r,-w if rot[0]>0 else w))
def cek(ad): t=time.time(); sc=bpy.context.scene; sc.render.filepath=OUT+ad+'.exr'; bpy.ops.render.render(write_still=True); print(ad,round(time.time()-t,1),'sn',len(sc.objects),flush=True)
ist=sys.argv[1:]; SH=2.9
if 'market' in ist:
    bas(SH); oda(mat('yer',(.80,.79,.75),.25,tur='karo',olc=1.2,r2=(.55,.54,.52)),mat('duv',(.90,.89,.84)),mat('tav',(.93,.93,.92)),mat('sup',(.16,.42,.36)))
    for x in(-2.6,0,2.6):
        for y in(1.2,3.4): panel(x,y,48)
    b=mat('rafb',(.93,.93,.94),.35); raf(-3.95,-.1,D-.02,.08,2.25,6,b,.36)
    # içecek dolabı
    for i in range(3):
        x=.15+i*1.25; K(x,D-.7,0,x+1.2,D,2.35,mat('dolap',(.16,.17,.19),.4)); K(x+.05,D-.72,.18,x+1.15,D-.66,2.10,mat('dic',(.93,.97,1),em=.9)); K(x+.05,D-.72,2.12,x+1.15,D-.70,2.33,mat('dust%d'%(i%2),((.10,.35,.75),(.80,.12,.12))[i%2],em=1.4))
        for j in range(5): z=.2+j*.38; dizi(x+.08,x+1.12,D-.82,z,('sise','teneke')[j%2],.2); K(x+.05,D-.90,z-.02,x+1.15,D-.72,z,mat('tel',(.8,.8,.82),.3,.8))
    # orta gondol ve meyve kasaları
    for x0 in(-3.4,): raf(x0,x0+2.2,3.75,.05,1.35,3,b,.34,arka=1)
    for i,(rk) in enumerate([(.90,.45,.08),(.75,.10,.08),(.55,.68,.14),(.93,.80,.20)]):
        x=-3.5+i*.62; K(x,2.1,.45,x+.58,2.7,.62,mat('kasa',(.70,.52,.32),tur='ahsap'),.01); K(x+.02,2.12,0,x+.56,2.68,.45,mat('yesil',(.18,.40,.24)))
        for k in range(46): ekle(torna('mey',[(.01,-.5),(.3,-.42),(.48,-.18),(.5,.05),(.38,.34),(.1,.42)],12),mat('m%d'%i,rk,.35),(x+R.uniform(.06,.52),R.uniform(2.16,2.64),.64+R.uniform(0,.07)),(0,0,0),(.09,.09,.09))
    K(1.7,2.55,0,3.7,3.15,.92,mat('kasap',(.16,.42,.36),.4)); K(1.65,2.5,.92,3.75,3.2,.97,mat('tezu',(.86,.84,.80),.25)); K(2.9,2.72,.97,3.3,3.0,1.12,mat('kk',(.12,.12,.13))); K(2.95,2.8,1.12,3.25,2.84,1.36,mat('ek',(.35,.65,.95),em=.8)); dizi(1.8,2.8,2.8,.97,'kutu'); cek('market')
if 'bar' in ist:
    bas(SH,.16); [lamba(x,2.2,HH-.08,42,(1,.80,.58),.5) for x in(-2.6,0,2.6)]; oda(mat('yer',(.42,.27,.17),.35,tur='ahsap',olc=1),mat('duv',(.24,.30,.33)),mat('tav',(.12,.12,.13)),mat('sup',(.10,.08,.07)))
    a=mat('ahs',(.42,.25,.14),.35,tur='ahsap',olc=1.5); K(-2.6,D-.04,0,2.9,D,HH,mat('tug_d',(.55,.27,.20),.8,tur='karo',olc=5,r2=(.50,.45,.40)))
    for j in range(4): z=1.15+j*.40; K(-2.3,D-.34,z-.035,2.6,D-.04,z,a); dizi(-2.25,2.55,D-.2,z,'sise',.3); K(-2.3,D-.06,z-.06,2.6,D-.045,z-.045,mat('led',(1,.70,.36),em=9))
    K(-2.6,D-1.55,0,2.9,D-.95,1.04,a); K(-2.72,D-1.68,1.04,3.0,D-.9,1.10,mat('ust',(.16,.10,.07),.18)); 
    for i in range(12): K(-2.55+i*.455,D-1.57,.10,-2.18+i*.455,D-1.55,.94,mat('pnl',(.33,.19,.11),.4))
    K(1.7,D-1.4,1.10,2.5,D-1.0,1.55,mat('krom',(.75,.75,.76),.2,1),.05); [ekle(torna('brd',BARDAK,14),mat('camb',(.85,.90,.92),.05),(x*.12-.6,D-1.3,1.10)) for x in range(9)]
    for i in range(6): tabure(-2.2+i*.9,D-2.05)
    for x in(-2,-.6,.8,2.2): sarkit(x,D-1.4,2.15,.22,mat('abjs',(.72,.48,.18),.3,.8),34)
    for x,y in((-3.0,1.3),(-1.0,1.2),(2.6,1.3)):
        masa(x,y,a); [sandalye(x+math.cos(q)*.66,y+math.sin(q)*.66,q-PI/2,mat('snd',(.15,.32,.30),.5)) for q in(.4,2.7,4.4)]; ekle(torna('mum',[(.04,0),(.045,.10)],14),mat('mm',(1,.60,.25),em=5),(x,y,.78)); sarkit(x,y,2.05,.17,mat('abjs'),16)
    afis(-3.35,1.35,.7,.95,(.86,.30,.20),(.95,.80,.45)); afis(3.45,1.35,.7,.95,(.14,.40,.48),(.95,.60,.30)); saksi(3.5,3.0,1.1); cek('bar')
if 'pizza' in ist:
    bas(SH,.14); oda(mat('yer',(.88,.86,.80),.25,tur='dama',r2=(.10,.10,.11),olc=2.4),mat('duv',(.92,.80,.60)),mat('tav',(.90,.86,.78)),mat('sup',(.55,.10,.08)))
    k=mat('krz',(.62,.09,.07),.35); K(-4,D-.03,0,4,D,1.05,mat('lam',(.55,.12,.09),.5)); K(-1.3,D-.9,0,1.5,D,2.0,mat('fir_d',(.66,.36,.26),.8,tur='karo',olc=6,r2=(.75,.70,.62)),.0); ekle(torna('kemer',[(1,0),(1,1)],32),mat('kor',(.05,.03,.02)),(.1,D-.88,1.12),(PI/2,0,0),(.48,.36,.06)); ekle(torna('ates',[(1,0),(1,1)],32),mat('ats',(1,.42,.08),em=14),(.1,D-.955,1.02),(PI/2,0,0),(.32,.14,.01)); lamba(.1,D-1.3,1.1,22,(1,.45,.12),.3)
    K(-1.7,D-1.75,0,1.9,D-1.35,1.0,mat('trz',(.93,.92,.88),.3)); K(-1.8,D-1.8,1.0,2.0,D-1.3,1.05,mat('ust',(.75,.73,.70),.2))
    for i in range(5): sil(-1.3+i*.62,D-1.55,1.05,.21,.025,mat('hamur',(.86,.62,.30))); sil(-1.3+i*.62,D-1.55,1.074,.175,.008,mat('sos',(.80,.28,.10))); [sil(-1.3+i*.62+math.cos(q*1.3)*.10,D-1.55+math.sin(q*1.3)*.10,1.082,.03,.006,mat('suc',(.60,.10,.08)),n=10) for q in range(5)]
    for x in(-3.1,3.1):
        for y in(3.4,1.5):
            K(x-.62,y+.42,.0,x+.62,y+.62,1.05,k,.05); K(x-.62,y-.62,.0,x+.62,y-.42,1.05,k,.05); K(x-.6,y+.05,.32,x+.6,y+.45,.46,k,.04); K(x-.6,y-.45,.32,x+.6,y-.05,.46,k,.04); K(x-.55,y-.3,.72,x+.55,y+.3,.76,mat('ort',(.94,.93,.90),.3,tur='dama',r2=(.78,.12,.10),olc=9)); sil(x,y,0,.04,.72,mat('krom',(.75,.75,.76),.2,1)); sarkit(x,y,1.95,.2,k,26); dizi(x-.1,x+.12,y,.76,'sise')
    for x in(-1,1.2): masa(x,1.35,mat('ort'),.36); [sandalye(x+math.cos(q)*.62,1.35+math.sin(q)*.62,q-PI/2,k) for q in(.9,2.6,4.6)]
    for x in(-2.2,0,2.2): lamba(x,2.4,HH-.08,34,(1,.86,.66),.5)
    afis(-2.6,1.4,.9,.8,(.96,.90,.76),(.80,.20,.12)); afis(2.8,1.4,.9,.8,(.14,.42,.28),(.95,.92,.86)); cek('pizza')
if 'oto' in ist:
    bas(SH); oda(mat('yer',(.48,.49,.50),.3),mat('duv',(.80,.80,.78)),mat('tav',(.75,.75,.75)),mat('sup',(.95,.62,.08)))
    for x in(-2.6,0,2.6): panel(x,1.4,55); panel(x,3.6,50)
    m=mat('rafm',(.85,.30,.08),.4)
    for j in range(3):
        z=.10+j*.82; [K(-3.95,D-.62+q,z,-.4,D-.57+q,z+.05,m) for q in(0,.42)]
        for i in range(9): lastik(-3.62+i*.375,D-.36,z+.37,.32,.23,(PI/2,0,PI/2-.0)) if 0 else lastik(-3.62+i*.375,D-.36,z+.37,.32,.23,(PI/2,0,1.25))
    for x in(-3.97,-.4): K(x-.03,D-.65,0,x+.03,D-.1,2.6,m)
    K(-.1,D-.05,.9,3.9,D-.02,2.5,mat('pano',(.22,.25,.30),.6))
    for i in range(6): lastik(.35+i*.62,D-.10,2.05,.26,.10)
    for i in range(16): x=.1+i*.235; h=R.uniform(.22,.5); K(x-.016,D-.09,1.62-h,x+.016,D-.05,1.62,mat('krom',(.75,.75,.76),.2,1)); K(x-.035,D-.1,1.55,x+.035,D-.05,1.64,mat('krom'))
    K(-.05,D-.95,0,3.9,D-.4,.92,mat('dlp',(.72,.10,.08),.35)); K(-.1,D-1.0,.92,3.95,D-.35,.97,mat('ust',(.35,.36,.38),.3,.6)); [K(i*.65+.02,D-.965,.10+j*.27,i*.65+.60,D-.95,.33+j*.27,mat('cek',(.80,.14,.10),.35)) for i in range(6) for j in range(3)]; dizi(.1,3.6,D-.7,.97,'teneke',1.5,pal=[(.90,.75,.10),(.12,.12,.14),(.80,.15,.10),(.15,.35,.65)])
    for x,y in((-3.4,2.9),(-2.6,2.7),(-3.0,3.5)): [lastik(x,y,.11+k*.215,.33,.21,(0,0,0)) for k in range(R.randint(3,5))]
    for x in(-.6,0,.6): ekle(torna('vrl',[(.28,0),(.29,.02),(.28,.30),(.295,.31),(.28,.33),(.28,.58),(.295,.60),(.28,.62),(.28,.86),(.29,.88),(.26,.89)],26),mat('vr%d'%(x*10),((.10,.30,.62),(.85,.60,.10),(.70,.12,.08))[int(x/.6+1)],.35),(x+.2,3.0+x*.25,0))
    raf(2.0,3.9,3.7,.05,1.4,3,mat('rafg',(.55,.56,.58),.4,.5),.36,pal=[(.90,.75,.10),(.12,.12,.14),(.80,.15,.10),(.15,.35,.65),(.9,.9,.9)]); afis(-.2,1.5,.0+.6,.8,(.10,.12,.16),(.95,.55,.10),yan=1); cek('oto')
if 'eczane' in ist:
    bas(SH,.22); oda(mat('yer',(.86,.88,.88),.15,tur='karo',olc=1,r2=(.70,.72,.72)),mat('duv',(.95,.97,.96)),mat('tav',(.97,.97,.97)),mat('sup',(.15,.62,.42)))
    for x in(-2.6,0,2.6): panel(x,1.3,55,(.94,.98,1)); panel(x,3.5,55,(.94,.98,1))
    b=mat('byz',(.97,.97,.97),.3); P=[(.95,.95,.95),(.75,.88,.95),(.90,.96,.90),(.85,.25,.25),(.30,.62,.80),(.25,.65,.45),(.96,.85,.55),(.88,.80,.92)]
    raf(-3.95,-1.05,D-.02,.75,2.35,5,b,.26,('kutu','kutu','kavanoz'),P); raf(1.05,3.95,D-.02,.75,2.35,5,b,.26,('kutu','kavanoz','kutu'),P); [K(x,D-.5,0,x+.7,D-.02,.72,mat('dk',(.80,.92,.87),.35),.01) for x in(-3.95,-3.22,-2.49,-1.76,1.05,1.78,2.51,3.24)]
    g=mat('hac',(.10,.80,.42),em=2.6); K(-.55,D-.06,1.55,.55,D-.02,1.90,g); K(-.175,D-.06,1.18,.175,D-.02,2.28,g); lamba(0,D-.4,1.7,8,(.3,1,.6),.5)
    K(-1.8,D-1.9,0,1.8,D-1.35,.98,b,.02); K(-1.8,D-1.93,.35,1.8,D-1.90,.55,mat('yst',(.15,.62,.42),.3)); K(-1.9,D-1.95,.98,1.9,D-1.3,1.03,mat('ct',(.80,.88,.88),.1)); K(.8,D-1.7,1.03,1.25,D-1.5,1.07,mat('kk',(.12,.12,.13))); K(.85,D-1.62,1.07,1.22,D-1.58,1.36,mat('ek',(.55,.80,.95),em=.9)); dizi(-1.6,.5,D-1.6,1.03,'kutu',4,pal=P)
    for x0 in(-3.75,2.1): raf(x0,x0+1.6,3.5,.05,1.35,3,b,.30,('kavanoz','kutu'),P)
    saksi(-1.35,1.2,.9); saksi(3.75,2.9,1); afis(2.9,1.1,.9,1.2,(.85,.94,.96),(.20,.62,.80),yan=0,y=.0+D-.29) if 0 else None; cek('eczane')
if 'berber' in ist:
    bas(SH,.12); oda(mat('yer',(.90,.88,.84),.2,tur='dama',r2=(.13,.13,.14),olc=2),mat('duv',(.80,.76,.68)),mat('tav',(.90,.88,.84)),mat('sup',(.35,.20,.12)))
    a=mat('ahs',(.36,.20,.11),.35,tur='ahsap',olc=1.5); K(-4,D-.04,0,4,D,1.0,a); K(-3.8,D-.45,.82,3.8,D-.04,.90,mat('mrm',(.90,.89,.87),.15)); K(-3.8,D-.42,.45,3.8,D-.05,.82,a)
    for i in range(4):
        x=-2.85+i*1.9; K(x-.52,D-.06,1.05,x+.52,D-.03,2.25,a); K(x-.46,D-.068,1.11,x+.46,D-.055,2.19,mat('ayna',(.86,.90,.92),.02,1)); [ekle(torna('amp2',[(.01,-.5),(.35,-.35),(.5,0),(.35,.35),(.01,.5)],12),mat('amp',(1,.86,.62),em=16),(x+s*.60,D-.1,1.2+j*.24),(0,0,0),(.09,.09,.09)) for s in(-1,1) for j in range(5)]; lamba(x,D-.9,2.3,24,(1,.88,.70),.5); dizi(x-.45,x+.45,D-.2,.90,R.choice(['sise','kavanoz']),2.)
        y=D-1.5; k=mat('dri',(.55,.09,.08),.3); r=mat('krom',(.75,.75,.76),.2,1); sil(x,y,0,.32,.05,r,n=28); sil(x,y,.05,.07,.38,r); K(x-.31,y-.30,.42,x+.31,y+.30,.58,k,.08); ekle(kutuM(.08),k,(x,y-.34,.92),(.18,0,0),(.56,.14,.74)); ekle(kutuM(.12),k,(x,y-.44,1.38),(.18,0,0),(.30,.10,.18)); [K(x+s*.36-.045,y-.28,.66,x+s*.36+.045,y+.22,.72,k,.02) for s in(-1,1)]; [K(x+s*.36-.02,y-.04,.46,x+s*.36+.02,y,.66,r) for s in(-1,1)]; K(x-.2,y+.52,.14,x+.2,y+.70,.18,r)
    for x in(-3.0,-1.0,1.0,3.0): lamba(x,1.8,HH-.08,30,(1,.90,.74),.4)
    K(-3.8,.9,.0,-1.4,1.5,.42,a); K(-3.8,.9,.42,-1.4,1.5,.54,mat('mnd',(.16,.32,.36),.5),.05); masa(-.7,1.2,a,.3,.45); saksi(3.6,1.4,1.1); 
    for j in range(12): K(3.05,D-3.9+0,.6+j*.085,3.25,D-3.7,.6+j*.085+.045,mat('dr%d'%(j%3),((.85,.12,.10),(.95,.95,.95),(.12,.25,.65))[j%3],.3,em=.4))
    afis(-3.4+.0,1.2,.6,.8,(.16,.28,.34),(.92,.82,.62),yan=-1); cek('berber')
if 'camasir' in ist:
    bas(SH,.2); oda(mat('yer',(.62,.74,.76),.2,tur='karo',olc=1.2,r2=(.48,.58,.60)),mat('duv',(.90,.93,.92)),mat('tav',(.95,.95,.95)),mat('sup',(.10,.45,.62)))
    for x in(-2.6,0,2.6): panel(x,1.3,55,(.92,.97,1)); panel(x,3.4,55,(.92,.97,1))
    b=mat('mk',(.93,.94,.95),.25); r=mat('krom',(.75,.75,.76),.2,1)
    def mkn(x,y,z,s=.38):
        K(x-s,y,z,x+s,y+.62,z+.92,b,.02); K(x-s+.03,y-.01,z+.76,x+s-.03,y,z+.88,mat('pn',(.14,.34,.50),.3)); ekle(torna('kapk',[(.27,0),(.27,.03),(.22,.045),(.20,.02)],28),r,(x,y,z+.42),(PI/2,0,0)); ekle(torna('kcam',[(.20,.0),(.17,.035),(.05,.05)],24),mat('kcm',(.10,.14,.18),.03),(x,y,z+.42),(PI/2,0,0)); q=R.choice([(.80,.30,.25),(.90,.85,.70),(.25,.45,.70),(.95,.95,.95)]); ekle(torna('cms',[(.15,0),(.10,.05),(.02,.06)],14),mat('c%s'%(q,),q),(x+.02,y-.012,z+.36),(PI/2,0,0),(1,.6,1)); [sil(x+s-.14-k*.09,y-.012,z+.82,.028,.012,mat('dgm',(.9,.9,.9)),(PI/2,0,0),12) for k in range(3)]
    for j in range(2):
        for i in range(9): mkn(-3.55+i*.88,D-.68,.10+j*.98)
    K(-3.97,D-.72,2.06,3.97,D-.02,2.35,mat('ust',(.10,.45,.62),.4)); K(-3.97,D-.7,0,3.97,D-.02,.10,mat('altk',(.35,.38,.40)))
    for i in range(4): 
        mkn(-3.3+i*.8,2.7,.0)
    K(-3.7,2.67,.92,-.5,3.35,.96,mat('tzg',(.85,.85,.82),.3)); K(.7,3.1,.42,3.6,3.52,.47,mat('bnk',(.95,.62,.15),.35),.02); [K(x,3.15,0,x+.05,3.47,.42,r) for x in(.8,2.1,3.4)]; [K(.7+i*.95,3.50,.55,.7+i*.95+.88,3.55,.95,mat('bnk'),.03) for i in range(3)]
    K(1.1,2.3,.25,1.75,2.75,.72,mat('sep',(.75,.78,.80),.3,.7)); [ekle(torna('hv',[(.02,-.4),(.4,-.25),(.5,0),(.35,.3),(.05,.4)],10),mat('hv%d'%(k%4),((.90,.88,.82),(.30,.50,.75),(.85,.40,.35),(.95,.95,.95))[k%4],.9),(1.2+R.random()*.45,2.35+R.random()*.35,.74+R.random()*.1),(R.random(),R.random(),0),(.3,.24,.2)) for k in range(12)]; cek('camasir')
if 'lobi' in ist:
    bas(4.3,.14); oda(mat('yer',(.80,.74,.64),.10,tur='karo',olc=.8,r2=(.55,.48,.38)),mat('duv',(.86,.76,.60)),mat('tav',(.93,.89,.80)),mat('sup',(.30,.18,.10)))
    a=mat('ahs',(.34,.19,.10),.3,tur='ahsap',olc=1.2); al=mat('altn',(.85,.64,.28),.25,1); K(-1.9,D-.06,0,1.9,D,3.3,a); [K(-1.9+i*.38,D-.09,.0,-1.87+i*.38,D-.05,3.3,al) for i in range(11)]
    K(-1.5,D-1.55,0,1.5,D-.95,1.05,a,.02); K(-1.6,D-1.62,1.05,1.6,D-.9,1.11,mat('mrm',(.93,.91,.87),.1)); K(-1.5,D-1.57,.12,1.5,D-1.55,.16,al); K(-1.5,D-1.57,.90,1.5,D-1.55,.94,al); ekle(torna('hls',[(1,0),(1,1)],40),al,(0,D-.09,2.35),(PI/2,0,0),(.55,.55,.03)); ekle(torna('hls2',[(1,0),(1,1)],40),mat('grn',(.12,.42,.36),.4),(0,D-.13,2.35),(PI/2,0,0),(.48,.48,.03)); lamba(0,D-.8,3.2,40,(1,.80,.55),.6)
    for x in(-2.7,2.7): sil(x,D-.9,0,.24,4.3,mat('stn',(.94,.90,.84),.2),n=28); sil(x,D-.9,0,.32,.2,al,n=28); sil(x,D-.9,4.05,.34,.25,al,n=28)
    for x,q in((-2.75,(.14,.42,.40)),(2.75,(.72,.30,.20))): k=mat('kol%s'%x,q,.7); K(x-.95,1.35,.12,x+.95,2.15,.42,k,.06); K(x-.95,2.0,.3,x+.95,2.25,.88,k,.08); [K(x+s*.95-.12,1.35,.12,x+s*.95+.12,2.2,.62,k,.07) for s in(-1,1)]; K(x-.5,.65,.36,x+.5,1.05,.40,mat('mrm')); [K(x+s*.44-.02,.7,0,x+s*.44+.02,1.0,.36,al) for s in(-1,1)]
    saksi(-1.35,2.6,1.5); saksi(1.35,2.6,1.5); saksi(-3.7,3.2,1.4); saksi(3.7,3.2,1.4)
    for i in range(3):
        r=.55-.14*i; ekle(torna('hlk%d'%i,[(1,0),(1.03,.02),(1.03,.06),(1,.08),(.97,.06),(.97,.02),(1,0)],48),al,(0,2.3,3.15+i*.22),(0,0,0),(r,r,1)); [ekle(torna('amp2',[(.01,-.5),(.35,-.35),(.5,0),(.35,.35),(.01,.5)],12),mat('amp',(1,.86,.62),em=16),(r*math.cos(q),2.3+r*math.sin(q),3.25+i*.22),(0,0,0),(.07,.07,.1)) for q in[k/(12-3*i)*2*PI for k in range(12-3*i)]]
    lamba(0,2.3,3.0,110,(1,.82,.58),.8); [lamba(x,1.6,4.2,50,(1,.84,.62),.6) for x in(-2.8,2.8)]; [lamba(x,4.2,4.1,24,(1,.80,.55),.4) for x in(-3.4,3.4)]; afis(-3.3,1.5,.8,1.1,(.20,.36,.42),(.95,.72,.40)); afis(3.3,1.5,.8,1.1,(.62,.26,.20),(.95,.86,.60)); cek('lobi')

def kitap(x0,x1,y,z):
    x=x0
    while x<x1-.05: w=R.uniform(.025,.06); h=R.uniform(.20,.31); o=K(x,y-.09,z,x+w,y+.09,z+h,mat('kit%d'%R.randint(0,6),R.choice([(.62,.16,.12),(.16,.30,.46),(.82,.66,.30),(.20,.38,.28),(.88,.84,.74),(.36,.22,.16),(.70,.40,.20)]),.6)); x+=w+(.12 if R.random()<.05 else .002)
if 'kitap' in ist:
    bas(4.3,.2); oda(mat('yer',(.52,.34,.20),.3,tur='ahsap',olc=1),mat('duv',(.30,.42,.40)),mat('tav',(.90,.88,.82)),mat('sup',(.16,.12,.09))); a=mat('ahs',(.46,.29,.16),.4,tur='ahsap',olc=1.4)
    for x0 in(-3.95,-2.0,.55,2.05):
        w=1.9 if x0 not in(.55,) else 1.45; K(x0,D-.36,0,x0+.04,D,3.3,a); K(x0+w-.04,D-.36,0,x0+w,D,3.3,a); K(x0,D-.03,0,x0+w,D,3.3,mat('ark',(.24,.15,.09)))
        for j in range(9): z=.08+j*.395; K(x0,D-.36,z-.03,x0+w,D,z,a); j<8 and kitap(x0+.05,x0+w-.05,D-.2,z)
    K(-.1,D-.05,0,.5,D-.02,2.6,mat('kapi',(.70,.60,.44))); 
    K(1.0,2.95,0,3.6,3.5,1.02,a,.02); K(.95,2.9,1.02,3.65,3.55,1.08,mat('mrm',(.92,.90,.86),.15)); K(2.5,3.05,1.08,3.2,3.45,1.5,mat('krom',(.75,.75,.76),.2,1),.05); [ekle(torna('brd',BARDAK,14),mat('camb',(.95,.95,.92),.2),(1.15+i*.11,3.2,1.08)) for i in range(9)]
    for x,y in((-3.0,2.6),(-1.2,2.9)): masa(x,y,a); [sandalye(x+math.cos(q)*.66,y+math.sin(q)*.66,q-PI/2,mat('snd',(.74,.52,.20),.5)) for q in(.4,2.7,4.4)]
    for x in(-3.0,-1.2,1.6,3.0): sarkit(x,2.9,2.55,.26,mat('abjs',(.80,.58,.24),.3,.8),60)
    for x in(-2.7,0,2.7): lamba(x,3.3,HH-.1,110,(1,.88,.70),.8); lamba(x,1.2,HH-.1,60,(1,.90,.74),.8)
    saksi(-3.6,3.9,1.5); saksi(.25,3.9,1.4); cek('kitap')
if 'galeri' in ist:
    bas(4.3,.26); oda(mat('yer',(.62,.60,.57),.12),mat('duv',(.95,.94,.92)),mat('tav',(.96,.96,.95)),mat('sup',(.92,.91,.89)))
    P=[((.86,.24,.16),(.96,.80,.30),(.10,.16,.28)),((.10,.38,.46),(.94,.90,.80),(.92,.48,.22)),((.16,.16,.18),(.90,.74,.24),(.80,.20,.24)),((.92,.86,.74),(.22,.44,.34),(.84,.40,.30))]
    for i,(x,w,h) in enumerate(((-2.85,1.5,1.9),(-.75,1.9,1.4),(1.4,1.3,1.9),(3.05,1.3,1.3))):
        z=1.75-h/2; q=P[i]; K(x-w/2,D-.07,z,x+w/2,D-.02,z+h,mat('t%d'%i,q[0],.7)); 
        for k in range(7):
            m=mat('t%d_%d'%(i,k%2),q[1+k%2],.7); rx=R.uniform(-.34,.34)*w; rz=z+h*R.uniform(.18,.82); s=R.uniform(.12,.3)*min(w,h)
            if k%3==0: sil(x+rx*.8,D-.075-.002*k,rz,s*.8,.003,m,(PI/2,0,0),36)
            else: K(x+max(-w/2,rx-s),D-.08-.002*k,max(z,rz-s*.35),x+min(w/2,rx+s),D-.075-.002*k,min(z+h,rz+s*.35),m)
        lamba(x,D-1.1,3.6,46,(1,.95,.86),.35)
    b=mat('kaide',(.97,.97,.96),.5); 
    for x,y in((-2.2,3.1),(1.9,3.0)): K(x-.28,y-.28,0,x+.28,y+.28,.95,b)
    br=mat('brnz',(.72,.46,.22),.25,1); [ekle(torna('hy%d'%k,[(1,-.06),(1.09,-.03),(1.09,.03),(1,.06),(.94,.03),(.94,-.03),(1,-.06)],40),br,(-2.2,3.1,1.40),(1.2+k*.5,k*.9,0),(.40-.09*k,)*3) for k in range(3)]
    for k in range(6): ekle(kutuM(.06),mat('mrmr',(.93,.91,.88),.25),(1.9,3.0,1.04+k*.17),(0,0,k*.28),(.40-k*.045,.40-k*.045,.16))
    K(-.75-.7,3.3,.36,-.75+.7,3.75,.46,mat('ban',(.14,.14,.15),.4),.03); [K(-.75+s*.6-.03,3.35,0,-.75+s*.6+.03,3.7,.36,mat('krom',(.75,.75,.76),.2,1)) for s in(-1,1)]
    for x in(-3.4,-1.2,1.2,3.4): K(x-.02,.2,HH-.12,x+.02,4.6,HH-.08,mat('ray',(.10,.10,.10))); lamba(x,2.2,HH-.12,70,(1,.95,.88),.6)
    cek('galeri')
if 'spor' in ist:
    bas(4.3,.2); oda(mat('yer',(.20,.21,.23),.45),mat('duv',(.86,.87,.88)),mat('tav',(.28,.29,.31)),mat('sup',(.95,.44,.10))); k=mat('kr',(.10,.10,.11),.35); r=mat('krom',(.75,.75,.76),.2,1); t=mat('tur',(.96,.42,.08),.4)
    K(-4,D-.03,2.5,4,D-.01,2.95,t); K(-3.9,D-.05,.35,3.9,D-.02,2.4,mat('ayna',(.80,.84,.87),.03,1))
    for i in range(4):
        x=-3.2+i*1.25; y=3.1; K(x-.36,y-.75,.06,x+.36,y+.75,.20,k,.03); K(x-.27,y-.7,.20,x+.27,y+.55,.215,mat('bnt',(.05,.05,.05),.7)); [K(x+s*.34-.03,y+.55,.2,x+s*.34+.03,y+.66,1.35,r) for s in(-1,1)]; ekle(kutuM(.03),k,(x,y+.6,1.42),(-.5,0,0),(.72,.05,.34)); ekle(kutuM(.01),mat('ek',(.30,.75,.95),em=1.5),(x,y+.565,1.44),(-.5,0,0),(.42,.03,.2)); [K(x+s*.34-.02,y-.1,.98,x+s*.34+.02,y+.62,1.03,k) for s in(-1,1)]
    for j in range(3): K(1.7,D-.85+j*.22,.35+j*.36,3.9,D-.55+j*.22,.40+j*.36,k)
    for j in range(3):
        for i in range(7): x=1.88+i*.3; q=(.075+.006*i); [sil(x,D-.80+j*.22+w,.40+j*.36+q,q,.10,k,(PI/2,0,0),6) for w in(.08,.30)]; sil(x,D-.52+j*.22,.40+j*.36+q,.017,.26,r,(PI/2,0,0),8)
    K(1.8,2.4,.42,3.0,2.75,.52,mat('min',(.75,.10,.08),.4),.04); [K(x,2.45,0,x+.05,2.7,.42,r) for x in(1.95,2.8)]; [K(1.95,y,0,2.0,y+.05,1.15,r) for y in(2.15,2.95)]; sil(2.0,1.75,1.18,.02,1.7,r,(-PI/2,0,0),10); [sil(2.0,y,1.18,.24-.03*(j%2),.05,(k,t)[j%2],(-PI/2,0,0),28) for j,y in enumerate((1.85,1.91,3.22,3.28))]
    for x,c in((-.2,t),(.35,mat('mvi',(.12,.40,.75),.35))): ekle(torna('top',[(.05,-1),(.5,-.87),(.87,-.5),(1,0),(.87,.5),(.5,.87),(.05,1)],28),c,(x+.9,1.9,.33),(0,0,0),(.33,.33,.33)) if x<0 else None
    for x in(-2.7,0,2.7): panel(x,1.6,120,(1,.97,.93),1.6,.2); panel(x,3.6,120,(1,.97,.93),1.6,.2)
    cek('spor')
if 'ofis' in ist:
    bas(4.3,.24); oda(mat('yer',(.44,.47,.52),.8),mat('duv',(.90,.90,.88)),mat('tav',(.94,.94,.93)),mat('sup',(.30,.32,.35))); a=mat('ahs',(.70,.52,.34),.4,tur='ahsap',olc=1.2); k=mat('kr',(.10,.10,.11),.35); b=mat('byz',(.94,.94,.93),.35); r=mat('krom',(.75,.75,.76),.2,1)
    K(-3.9,D-.04,.0,-.6,D-.01,4.3,mat('vrg',(.14,.36,.42))); K(-.4,D-.5,0,3.9,D-.02,.8,a); [K(-.4+i*.86+.01,D-.52,.05,.44+i*.86,D-.5,.76,b) for i in range(5)]; dizi(-.3,1.4,D-.25,.8,'kutu',3,pal=[(.9,.9,.88),(.3,.4,.5),(.75,.55,.3)]); saksi(3.4,D-.27,.8,.8); afis(1.6,1.7,1.6,1.1,(.92,.72,.32),(.20,.36,.46)); afis(-2.2,1.6,1.3,1.3,(.90,.88,.82),(.84,.40,.26))
    for x in(-2.7,-.2,2.3):
        for y,s in((3.55,1),(2.55,-1)):
            K(x-.85,y-.36,.70,x+.85,y+.36,.74,a); [K(x+q*.8-.025,y-.33,0,x+q*.8+.025,y+.33,.70,k) for q in(-1,1)]
            for q in(-.38,.38): K(x+q-.27,y-.02,.84,x+q+.27,y+.01,1.18,k,.02); K(x+q-.25,y-.028,.86,x+q+.25,y-.02,1.16,mat('ek%d'%(q>0),((.42,.68,.92),(.90,.92,.94))[q>0],em=.9)); K(x+q-.02,y,.74,x+q+.02,y+.03,.86,k)
            K(x-.2,y-.27,.74,x+.2,y-.14,.755,k); yy=y-.72; K(x-.24,yy-.22,.44,x+.24,yy+.22,.51,mat('klt',(.92,.46,.14),.6),.03); ekle(kutuM(.04),mat('klt'),(x,yy-.24,.86),(.1,0,0),(.44,.06,.56)); sil(x,yy,.06,.03,.38,r); [ekle(kutuM(),k,(x+.14*math.cos(q),yy+.14*math.sin(q),.05),(0,0,q),(.30,.04,.03)) for q in(0,1.257,2.513,3.77,5.03)]
        K(x-.95,3.03,HH-1.3,x+.95,3.09,HH-1.24,mat('led2',(1,.96,.88),em=9)); [sil(x+q,3.06,HH-1.24,.006,1.24,k) for q in(-.8,.8)]; o=lamba(x,3.06,HH-1.34,95,(1,.95,.86),1.8); o.data.shape='RECTANGLE'; o.data.size_y=.1; lamba(x,1.2,HH-.1,70,(1,.95,.88),.8)
    saksi(-3.6,4.3,1.5); saksi(1.05,3.9,1.2); cek('ofis')
