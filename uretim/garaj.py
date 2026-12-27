import bpy,math,random,sys,struct,json
import numpy as np
random.seed(4); OR=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 64; RES=2048
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=OR; sc.cycles.max_bounces=5; sc.cycles.diffuse_bounces=4; sc.cycles.caustics_reflective=False; sc.cycles.caustics_refractive=False; sc.view_settings.view_transform='Standard'
W,D,H=6.0,5.0,4.2 # yarım en, yarım derinlik, yükseklik (x: en, y: derinlik; kapı y=-D)
MZ={}
def mz(ad,renk,r=.8,met=0,em=0,gur=0,ol=6,renk2=None,img=None):
    if ad in MZ: return MZ[ad]
    m=bpy.data.materials.new(ad); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(*renk,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=met; b.inputs['Specular IOR Level'].default_value=.25
    if em: b.inputs['Emission Color'].default_value=(*renk,1); b.inputs['Emission Strength'].default_value=em
    if gur:
        tc=n.new('ShaderNodeTexCoord'); t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=ol; t.inputs['Detail'].default_value=8; t.inputs['Roughness'].default_value=.65; x=n.new('ShaderNodeValToRGB'); x.color_ramp.elements[0].position=.30; x.color_ramp.elements[1].position=.72; r2=renk2 or tuple(v*(1-gur) for v in renk); x.color_ramp.elements[0].color=(*r2,1); x.color_ramp.elements[1].color=(*renk,1); l.new(tc.outputs['Object'],t.inputs['Vector']); l.new(t.outputs['Fac'],x.inputs['Fac']); l.new(x.outputs['Color'],b.inputs['Base Color'])
    if img:
        t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); l.new(t.outputs['Color'],b.inputs['Base Color'])
        if em: l.new(t.outputs['Color'],b.inputs['Emission Color'])
    MZ[ad]=m; return m
OB=[]
def ekle(o,m): o.data.materials.clear(); o.data.materials.append(m); OB.append(o); return o
def kutu(x0,y0,z0,x1,y1,z1,m,eg=0,rz=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),rotation=(0,0,rz)); o=bpy.context.object; o.scale=(abs(x1-x0),abs(y1-y0),abs(z1-z0)); bpy.ops.object.transform_apply(location=False,rotation=False)
    if eg: b=o.modifiers.new('b','BEVEL'); b.width=eg; b.segments=2; bpy.ops.object.modifier_apply(modifier='b')
    return ekle(o,m)
def sil(x,y,z,r,h,m,n=16,rot=(0,0,0),r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=n,radius1=r,radius2=r if r2 is None else r2,depth=h,location=(x,y,z),rotation=rot); o=bpy.context.object; bpy.ops.object.shade_smooth_by_angle(angle=.7); return ekle(o,m)
def halka(x,y,z,R,r,m,rot=(0,0,0),n=20,k=8): bpy.ops.mesh.primitive_torus_add(major_radius=R,minor_radius=r,major_segments=n,minor_segments=k,location=(x,y,z),rotation=rot); o=bpy.context.object; bpy.ops.object.shade_smooth(); return ekle(o,m)
def duz(P,m,uv=None): me=bpy.data.meshes.new('d'); me.from_pydata(P,[],[tuple(range(len(P)))]); o=bpy.data.objects.new('d',me); sc.collection.objects.link(o); return ekle(o,m)
def yazi(t,x,y,z,b,m,rot,kal=.012,egri=.012):
    c=bpy.data.curves.new('y','FONT'); c.body=t; c.size=b; c.align_x='CENTER'; c.extrude=.004; c.bevel_depth=egri; c.resolution_u=3; c.bevel_resolution=1; o=bpy.data.objects.new('y',c); sc.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=rot; bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.convert(target='MESH'); o=bpy.context.object; o.select_set(False); return ekle(o,m)
beton=mz('beton',(.34,.33,.31),.75,gur=.55,ol=1.1,renk2=(.17,.16,.15)); tugla=None
# tuğla duvar
def duvarMz(ad,c1,c2,hr,sc_=1.0):
    m=bpy.data.materials.new(ad); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Roughness'].default_value=.9; b.inputs['Specular IOR Level'].default_value=.1; tc=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); t=n.new('ShaderNodeTexBrick'); t.inputs['Color1'].default_value=(*c1,1); t.inputs['Color2'].default_value=(*c2,1); t.inputs['Mortar'].default_value=(*hr,1); t.inputs['Scale'].default_value=1; t.inputs['Brick Width'].default_value=.30; t.inputs['Row Height'].default_value=.10; t.inputs['Mortar Size'].default_value=.008; l.new(tc.outputs['UV'],mp.inputs['Vector']); l.new(mp.outputs['Vector'],t.inputs['Vector']); no=n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value=1.3; no.inputs['Detail'].default_value=9; mx=n.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=.75; r=n.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[0].color=(.35,.33,.30,1); r.color_ramp.elements[1].position=.62; l.new(tc.outputs['Object'],no.inputs['Vector']); l.new(no.outputs['Fac'],r.inputs['Fac']); l.new(t.outputs['Color'],mx.inputs[6]); l.new(r.outputs['Color'],mx.inputs[7]); l.new(mx.outputs[2],b.inputs['Base Color']); return m
tugU=duvarMz('tugU',(.62,.58,.50),(.55,.50,.43),(.40,.37,.33)); tugA=duvarMz('tugA',(.07,.24,.26),(.06,.20,.22),(.05,.14,.15))
def duvar(ax,ay,bx,by,z0,z1,m): # içe bakan duvar parçası, uv metre
    o=duz([(ax,ay,z0),(bx,by,z0),(bx,by,z1),(ax,ay,z1)],m); L=math.hypot(bx-ax,by-ay); u=o.data.uv_layers.new(name='metre'); 
    for i,c in enumerate([(0,z0),(L,z0),(L,z1),(0,z1)]): u.data[i].uv=c
    return o
YE=1.35
for (a,b,c,d) in ((-W,D,W,D),(-W,-D,-W,D),(W,D,W,-D)):
    duvar(a,b,c,d,0,YE,tugA); duvar(a,b,c,d,YE,H,tugU)
    
for x0,x1 in ((-W,-2.6),(2.2,W)): duvar(x1,-D,x0,-D,0,YE,tugA); duvar(x1,-D,x0,-D,YE,H,tugU)
duvar(2.2,-D,-2.6,-D,3.35,H,tugU)
duz([(-W,-D,0),(W,-D,0),(W,D,0),(-W,D,0)],beton)
tavan=mz('tavan',(.30,.29,.27),.9,gur=.4,ol=2); o=duz([(-W,D,H),(W,D,H),(W,-D,H),(-W,-D,H)],tavan)
cel=mz('celik',(.12,.13,.14),.5,.6); krm=mz('krom',(.55,.56,.58),.25,.9); boyaK=mz('kirmizi',(.46,.035,.025),.35,.1,gur=.25,ol=5); sari=mz('sari',(.75,.42,.03),.5); lastik=mz('lastik',(.022,.022,.024),.85); ahsap=mz('ahsap',(.36,.20,.09),.7,gur=.5,ol=3); koyuA=mz('koyuahsap',(.16,.085,.04),.6,gur=.4,ol=4); siyah=mz('siyah',(.02,.02,.022),.4); bey=mz('beyaz',(.70,.69,.65),.6,gur=.2,ol=4); mavi=mz('mavi',(.03,.12,.30),.5,gur=.3,ol=4); yes=mz('yesil',(.05,.20,.09),.6); karton=mz('karton',(.42,.28,.15),.9,gur=.2,ol=6); deri=mz('deri',(.17,.06,.035),.45,gur=.45,ol=7); bez=mz('bez',(.30,.30,.28),.95,gur=.4,ol=9)
# çelik kiriş ve kolonlar
for y in (-2.4,.4,3.2): kutu(-W,y-.10,H-.36,W,y+.10,H-.30,cel); kutu(-W,y-.025,H-.30,W,y+.025,H-.06,cel); kutu(-W,y-.10,H-.06,W,y+.10,H-.01,cel)
for x in (-W+.12,W-.12):
    for y in (-2.4,3.2): kutu(x-.11,y-.13,0,x+.11,y+.13,H-.36,cel)
# kepenk: üstte toplanmış, yarı açık; rayları
for i in range(9): kutu(-2.6,-D-.02,2.52+i*.095,2.2,-D+.03,2.605+i*.095,bey,.012)
kutu(-2.62,-D-.06,2.44,2.22,-D+.06,2.53,cel); sil(-.2,-D+.24,3.42,.22,4.9,bey,20,(0,math.pi/2,0))
for x in (-2.66,2.26): kutu(x-.05,-D-.03,0,x+.05,-D+.10,3.5,cel)
# dışarısı
dis=mz('dis',(.62,.74,.92),1,em=5.5); kum=mz('disyer',(.80,.66,.50),1,em=2.2); duz([(-7,-D-5,-.2),(7,-D-5,-.2),(7,-D-5,5),(-7,-D-5,5)],dis); duz([(-7,-D,0),(7,-D,0),(7,-D-5,0),(-7,-D-5,0)],kum)
# lambalar
fl=mz('floresan',(1,.93,.80),1,em=30)
for x,y in ((-3.1,1.8),(2.9,1.8),(-.1,-1.0)):
    kutu(x-.75,y-.13,3.44,x+.75,y+.13,3.52,bey,.02); kutu(x-.70,y-.035,3.40,x+.70,y+.035,3.44,fl); 
    for q in (-.6,.6): kutu(x+q-.008,y-.008,3.5,x+q+.008,y+.008,H,siyah)
# sol duvar: tezgâh + takım panosu
kutu(-W+.05,-1.6,.86,-W+.80,2.4,.94,ahsap,.01); 
for y in (-1.55,.35,2.32): kutu(-W+.10,y,0,-W+.74,y+.07,.86,cel)
kutu(-W+.12,-1.4,.20,-W+.72,.3,.24,ahsap); kutu(-W+.12,.5,0,-W+.72,1.5,.84,boyaK,.015)
for i in range(4): kutu(-W+.72,.54,.05+i*.20,-W+.735,1.46,.22+i*.20,boyaK,.006); kutu(-W+.735,.75,.13+i*.20,-W+.755,1.25,.15+i*.20,krm)
kutu(-W+.02,-1.5,1.10,-W+.05,2.3,2.35,koyuA)
for i in range(26): # anahtarlar
    y=-1.38+i*.14; L=.16+.011*(i%9)+.10*(i%3==0); z=2.18-(i%2)*.55; kutu(-W+.055,y-.012,z-L,-W+.07,y+.012,z,krm); halka(-W+.065,y,z-L-.02,.024,.009,krm,(0,math.pi/2,0),10,5); sil(-W+.065,y,z+.012,.026,.012,krm,8,(0,math.pi/2,0))
for i,(y,z) in enumerate(((1.75,1.45),(2.05,1.42))): halka(-W+.09,y,z,.13+.02*i,.012,siyah,(0,math.pi/2,0))
kutu(-W+.30,-1.1,.94,-W+.62,-.86,1.12,mavi,.02); kutu(-W+.26,-1.02,1.12,-W+.66,-.94,1.20,cel,.01); sil(-W+.70,-.98,1.05,.012,.34,krm,8,(math.pi/2,0,0)) # mengene
for (x,y,r,h,m) in ((-W+.3,.0,.05,.20,yes),(-W+.45,.12,.045,.16,sari),(-W+.28,.25,.06,.13,boyaK),(-W+.55,1.9,.07,.22,siyah)): sil(x,y,.94+h/2,r,h,m,14)
kutu(-W+.25,1.55,.94,-W+.62,1.82,1.13,koyuA,.015); kutu(-W+.62,1.60,.97,-W+.628,1.77,1.10,siyah); kutu(-W+.60,1.62,1.13,-W+.61,1.63,1.55,krm) # radyo
# arka duvar: şehir haritası, raf, neon
hm=mz('harita',(1,1,1),.8,img='/home/claude/dl/set/harita.png'); o=duz([(1.15,D-.03,1.25),(3.35,D-.03,1.25),(3.35,D-.03,3.05),(1.15,D-.03,3.05)],hm); u=o.data.uv_layers.new(name='metre')
for i,c in enumerate([(.02,.42),(.60,.42),(.60,.98),(.02,.98)]): u.data[i].uv=c
for a,b in (((1.10,1.20),(3.40,1.25)),((1.10,3.05),(3.40,3.10)),((1.10,1.25),(1.15,3.05)),((3.35,1.25),(3.40,3.05))): kutu(a[0],D-.06,a[1],b[0],D-.01,b[1],koyuA)
ip=mz('ip',(.65,.02,.02),.8); PN=[(1.55,2.55),(2.1,1.75),(2.75,2.35),(2.35,2.85),(1.7,1.55),(3.05,1.62)]
for x,z in PN: sil(x,D-.055,z,.022,.03,ip,10,(math.pi/2,0,0))
for i,j in ((0,1),(1,2),(2,3),(1,4),(2,5)):
    a,b=PN[i],PN[j]; L=math.hypot(b[0]-a[0],b[1]-a[1]); sil((a[0]+b[0])/2,D-.07,(a[1]+b[1])/2,.0045,L,ip,5,(0,math.atan2(b[0]-a[0],b[1]-a[1]),0))
for (x,z,m,r) in ((3.02,2.72,bey,.1),(1.42,1.98,sari,-.12),(2.95,1.95,bey,.06)): o=kutu(x-.11,D-.052,z-.08,x+.11,D-.048,z+.08,m); o.rotation_euler=(0,r,0)
for x in (-2.6,-.45): 
    for y in (D-.52,D-.06): kutu(x-.02,y-.02,0,x+.02,y+.02,2.5,cel)
for z in (.35,.95,1.55,2.15): kutu(-2.62,D-.54,z,-.43,D-.04,z+.03,cel)
RK=[karton,bey,mavi,boyaK,yes,sari,karton,siyah]
for z in (.38,.98,1.58,2.18):
    x=-2.52
    while x<-.7:
        w=random.uniform(.12,.42); h=random.uniform(.12,.46); d=random.uniform(.22,.40); 
        if x+w>-.48: break
        if random.random()<.35: sil(x+w/2,D-.30,z+h*.35,min(w,.24)/2,h*.7,random.choice(RK),14)
        else: kutu(x,D-.10-d,z,x+w,D-.10,z+h,random.choice(RK),.008)
        x+=w+random.uniform(.02,.10)
npe=mz('neonp',(1,.08,.36),1,em=11); nma=mz('neonm',(.06,.72,1),1,em=9); yazi('RIZA OTO',-1.55,D-.07,2.98,.50,npe,(math.pi/2,0,0)); yazi('TAMiR  -  BOYA  -  SIR',-1.55,D-.07,2.72,.155,nma,(math.pi/2,0,0),egri=.005)
# Mira köşesi (sağ arka): masa, ekranlar, kasa dolabı
kutu(3.75,D-1.35,.72,W-.25,D-.45,.77,koyuA,.01); 
for x in (3.80,W-.32): 
    for y in (D-1.30,D-.52): kutu(x,y,0,x+.05,y+.05,.72,cel)
eg=[(.02,.55,.62),(.04,.50,.20),(.55,.18,.03)]
for i,(x,r) in enumerate(((4.15,.32),(4.85,0),(5.42,-.42))):
    ek=mz('ekran%d'%i,eg[i],1,em=2.6,gur=.92,ol=9,renk2=(.004,.02,.03)); b=bpy.data.materials['ekran%d'%i].node_tree; rm=[q for q in b.nodes if q.type=='VALTORGB'][0]; b.links.new(rm.outputs['Color'],b.nodes['Principled BSDF'].inputs['Emission Color']); rm.color_ramp.interpolation='CONSTANT'; rm.color_ramp.elements[1].position=.56
    o=kutu(x-.31,D-.80,.98,x+.31,D-.76,1.36,siyah,.008,r); c,s=math.cos(r),math.sin(r); q=lambda u,v:(x+u*c+.024*s,D-.78+u*s-.024*c,v); duz([q(-.29,1.0),q(.29,1.0),q(.29,1.34),q(-.29,1.34)],ek); kutu(x-.03,D-.76,.77,x+.03,D-.72,1.1,siyah); kutu(x-.12,D-.86,.77,x+.12,D-.66,.785,siyah)
kutu(4.55,D-1.18,.77,5.10,D-1.02,.79,siyah,.005); kutu(5.25,D-1.15,.77,5.32,D-1.05,.80,siyah,.01); sil(4.02,D-1.12,.82,.038,.10,bey,14); halka(4.065,D-1.12,.82,.026,.006,bey,(math.pi/2,0,0),12,5)
kutu(W-.75,1.55,0,W-.10,2.35,1.95,siyah,.01)
led=[mz('ledy',(.1,1,.3),1,em=9),mz('ledm',(.1,.4,1),1,em=9),mz('ledk',(1,.15,.05),1,em=9)]
for i in range(9):
    kutu(W-.77,1.62,.18+i*.19,W-.75,2.28,.33+i*.19,cel)
    for j in range(5): kutu(W-.778,1.70+j*.05,.25+i*.19,W-.77,1.715+j*.05,.262+i*.19,led[(i*3+j*5)%7%3])
# döner koltuk
kutu(4.62,2.75,.46,5.12,3.22,.54,siyah,.03); kutu(4.64,2.70,.60,5.10,2.77,1.12,siyah,.03); sil(4.87,2.98,.27,.03,.38,krm,10); 
for i in range(5): a=i*math.tau/5; o=kutu(4.87-.02,2.98,.05,4.87+.02,3.26,.09,siyah); o.location=(4.87+.14*math.sin(a),2.98+.14*math.cos(a),.07); o.rotation_euler=(0,0,-a)
# sağ duvar: eski koltuk, sehpa, çay
kutu(W-1.05,-2.55,.12,W-.12,-.55,.44,deri,.05); kutu(W-.40,-2.55,.40,W-.10,-.55,.98,deri,.07); 
for y in (-2.62,-.72): kutu(W-1.08,y,.10,W-.14,y+.24,.66,deri,.06)
for y in (-2.30,-1.52): kutu(W-1.02,y,.42,W-.42,y+.74,.56,deri,.05)
kutu(3.55,-2.15,.38,4.35,-1.05,.42,koyuA,.01); 
for x in (3.60,4.26): 
    for y in (-2.10,-1.14): kutu(x,y,0,x+.05,y+.05,.38,koyuA)
cay=mz('cay',(.45,.09,.01),.2); cam=mz('camb',(.60,.55,.48),.15); 
for x,y in ((3.80,-1.75),(4.08,-1.40)): sil(x,y,.427,.060,.008,bey,16); sil(x,y,.475,.030,.085,cay,14,r2=.034); sil(x,y,.520,.034,.012,cam,14)
sil(3.95,-1.60,.50,.075,.13,krm,16,r2=.05)
o=duz([(W-.02,-2.0,1.5),(W-.02,-1.1,1.5),(W-.02,-1.1,2.75),(W-.02,-2.0,2.75)][::-1],mz('afis',(.80,.35,.08),.7,gur=.9,ol=2.2,renk2=(.06,.10,.28))); o=duz([(W-.02,-.6,1.6),(W-.02,.2,1.6),(W-.02,.2,2.6),(W-.02,-.6,2.6)][::-1],mz('afis2',(.75,.70,.55),.7,gur=.95,ol=3,renk2=(.45,.04,.03)))
# lastikler, variller, kriko, tüp
for (x,y,n) in ((-4.9,3.9,4),(-4.15,4.15,3),(5.2,-3.9,3)):
    for i in range(n): halka(x+random.uniform(-.03,.03),y+random.uniform(-.03,.03),.13+i*.245,.235,.115,lastik,(0,0,random.random()*3),22,10)
for x,y,m in ((-5.35,-3.0,mavi),(-5.35,-3.75,boyaK),(-4.7,-3.95,mavi)): 
    sil(x,y,.44,.29,.88,m,24); 
    for z in (.30,.60): halka(x,y,z,.292,.012,m,(0,0,0),24,5)
    halka(x,y,.88,.28,.014,m,(0,0,0),24,5)
kutu(-3.9,-4.4,0,-3.4,-3.9,.34,sari,.02); kutu(-3.8,-4.3,.34,-3.5,-4.0,.62,karton,.01)

vek=mz('vekil',(.10,.02,.02),.6)
for (a,b,c,d,e,f) in ((-.88,-2.45,.24,.88,2.45,.95),(-.72,-1.7,.95,.72,.9,1.32)):
    o=kutu(a,b,c,d,e,f,vek,.12); o.rotation_euler=(0,0,.42); q=(b+e)/2; o.location=(-3.5-math.sin(.42)*q,-.5+math.cos(.42)*q,(c+f)/2)
for sx in (-.8,.8):
    for sy in (-1.55,1.5): c,s_=math.cos(.42),math.sin(.42); sil(-3.5+sx*c-sy*s_,-.5+sx*s_+sy*c,.33,.33,.24,vek,18,(0,math.pi/2,.42))
# ışık: kapıdan güneş
s=bpy.data.lights.new('g','SUN'); s.energy=9; s.color=(1,.80,.55); s.angle=.02; o=bpy.data.objects.new('g',s); sc.collection.objects.link(o); o.rotation_euler=(math.radians(52),0,math.radians(-22))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.06,.08,1); w.node_tree.nodes['Background'].inputs[1].default_value=.4
if 'bak' in sys.argv:
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); sc.collection.objects.link(o); sc.camera=o; c.lens=20; sc.render.resolution_x=900; sc.render.resolution_y=506; sc.cycles.use_denoising=True
    from mathutils import Vector
    for i,(p,h) in enumerate((((3.8,-4.2,2.2),(-2.5,3,1.1)),((-4.6,-3.6,1.9),(3.6,3.4,1.2)))): o.location=p; o.rotation_euler=(Vector(h)-Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'/tmp/set{i}.png'; bpy.ops.render.render(write_still=True)
    sys.exit()
# birleştir, dış düzlemler hariç; atlas uv; pişir
for o in bpy.context.scene.objects: o.select_set(False)
pis=[o for o in OB if o.data.materials[0].name not in('dis','disyer','vekil')]
import bmesh
for o in pis:
    if 'metre' not in o.data.uv_layers:
        while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
        o.data.uv_layers.new(name='metre')
    o.data.uv_layers['metre'].active_render=True; o.select_set(True)
bpy.context.view_layer.objects.active=pis[0]; bpy.ops.object.join(); G=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
u=G.data.uv_layers.new(name='atlas'); G.data.uv_layers.active=u; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0012,area_weight=0,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.0012,rotate=True); bpy.ops.object.mode_set(mode='OBJECT')
im=bpy.data.images.new('p',RES,RES,float_buffer=True); 
for m in G.data.materials: n=m.node_tree.nodes.new('ShaderNodeTexImage'); n.image=im; m.node_tree.nodes.active=n
sc.render.bake.margin=6; sc.render.bake.use_pass_glossy=False; bpy.ops.object.bake(type='COMBINED',pass_filter={'EMIT','DIRECT','INDIRECT','DIFFUSE','COLOR'} if False else {'EMIT','DIRECT','INDIRECT','DIFFUSE'},uv_layer='atlas')
a=np.array(im.pixels[:],np.float32).reshape(RES,RES,4)[::-1,:,:3]; np.save('/home/claude/dl/set/pis.npy',a)
me=G.data; me.calc_loop_triangles(); uv=me.uv_layers['atlas'].data; V={};P=[];U=[];I=[]
for t in me.loop_triangles:
    for li in t.loops:
        k=(me.loops[li].vertex_index,round(uv[li].uv[0],5),round(uv[li].uv[1],5)); j=V.get(k)
        if j is None: j=V[k]=len(P); c=me.vertices[k[0]].co; P.append((c.x,c.z,-c.y)); U.append((uv[li].uv[0],1-uv[li].uv[1]))
        I.append(j)
P=np.array(P,np.float32);U=(np.clip(np.array(U),0,1)*65535).astype(np.uint16);I=np.array(I,np.uint32 if len(P)>65535 else np.uint16); print('nokta',len(P),'ucgen',len(I)//3)
open('/home/claude/oyun/varlik/garaj.bin','wb').write(struct.pack('<2I',len(P),len(I))+P.tobytes()+U.tobytes()+I.tobytes())
