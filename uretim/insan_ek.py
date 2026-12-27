import bpy,glob,os,json,struct,sys,math
import numpy as np
from mathutils import Matrix,Vector,Quaternion
from PIL import Image
KEEP=['Pelvis','Spine','Spine1','Spine2','Neck','Head','L Clavicle','L UpperArm','L Forearm','L Hand','R Clavicle','R UpperArm','R Forearm','R Hand','L Thigh','L Calf','L Foot','R Thigh','R Calf','R Foot']
PAR=[-1,0,1,2,3,4,3,6,7,8,3,10,11,12,0,14,15,0,17,18]
IDX={n:i for i,n in enumerate(KEEP)}
C=np.array([[1,0,0],[0,0,1],[0,-1,0]],float) # z-up -> y-up
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def nm(b): return b.replace('Bip01 ','')
out={'bones':KEEP,'par':PAR,'av':{}}
AV=[('p1','Male_Adult_07',2600,1024),('p2','Female_Adult_04',2600,1024),('polis','Police_Male_03',1500,768),('swat','Police_Female_01',1500,768),('kobra','Male_Adult_10',1400,768),('golge','Male_Adult_18',1400,768),('patron','Male_Adult_03',1500,768),
('s1','Male_Adult_02',1200,512),('s2','Male_Adult_12',1200,512),('s3','Male_Adult_17',1200,512),('s4','Female_Adult_01',1200,512),('s5','Female_Adult_08',1200,512),('s6','Female_Adult_12',1200,512),('s7','Business_Male_01',1200,512),('s8','Female_Adult_03',1200,512)]
YENI=[('riza','Male_Adult_05',2600,1024),('mira','Female_Adult_05',2600,1024),('kralice','Business_Female_03',2400,1024),('selim','Business_Male_05',2400,1024),('kaptan','Security_Male_01',2400,1024),('s9','Male_Adult_01',1200,512),('s10','Female_Adult_13',1200,512),('s11','Male_Adult_06',1200,512),('s12','Female_Adult_17',1200,512),('s13','Male_Adult_16',1200,512),('s14','Female_Party_01',1200,512),('s15','Male_Adult_08',1200,512),('b1','Sports_Male_01',1200,512)]
ESK=[(a,b,0,0) for a,b,*_ in AV]
out=json.load(open('../src/av.json')); blob=bytearray(open('../varlik/insan.bin','rb').read())

def put(a):
    while len(blob)%4: blob.append(0)
    o=len(blob); blob.extend(a.tobytes()); return [o,int(a.size)]
for key,folder,tris,tw in YENI+ESK:
    if key+'_u' in out['av']: continue
    reset(); bpy.ops.import_scene.fbx(filepath=f'av/{folder}/{folder}.fbx')
    arm=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0]
    ms=[o for o in bpy.context.scene.objects if o.type=='MESH']
    ob=max(ms,key=lambda o:len(o.data.polygons))
    if key=='p1': print([ (o.name,len(o.data.polygons)) for o in ms])
    # rest
    rest=np.zeros((20,4,4))
    for b in arm.data.bones:
        n=nm(b.name)
        if n in IDX: 
            m=np.array(arm.matrix_world@b.matrix_local); rest[IDX[n]]=m
    # atlas
    ESKI=tris==0; tris=tris or 1200; tw=tw or 512
    H=tw*3//4; S=tw/1024
    at=Image.new('RGBA',(1024,768),(128,128,128,255))
    T={}
    for f in glob.glob(f'av/{folder}/*.tga'):
        k=os.path.basename(f).split('_')[1]; T[k]=Image.open(f)
    slots={'body':(0,0,512,512),'head':(512,0,512,512),'opacity':(0,512,512,256),'equipment':(512,512,256,256),'pistol':(768,512,256,256)}
    if key=='swat': slots['helmet']=slots.pop('pistol')
    DROP={'shotgun','machinegun','pistol'} if key=='swat' else set()
    for k,im in T.items():
        if k in DROP: continue
        x,y,w,h=slots.get(k,slots['equipment']); im=im.convert('RGBA')
        if k=='opacity':
            # bleed colour under alpha
            a=np.array(im); 
            r=im.resize((w,h),Image.LANCZOS)
        else: r=im.resize((w,h),Image.LANCZOS)
        at.paste(r,(x,y))
    at=at.resize((tw,H),Image.LANCZOS)
    if not ESKI: at.save(f'../varlik/{key}.webp',quality=84,method=6,exact=True)
    # decimate
    bpy.context.view_layer.objects.active=ob
    n0=sum(len(p.vertices)-2 for p in ob.data.polygons)
    md=ob.modifiers.new('d','DECIMATE'); md.ratio=min(1,tris/n0); md.use_collapse_triangulate=True
    while ob.modifiers[0].name!='d': bpy.ops.object.modifier_move_up(modifier='d')
    for m in list(ob.modifiers):
        if m.type=='ARMATURE': m.show_viewport=False
    for ek,hd in ((('_u',150),) if ESKI else (('',tris),('_l',430),('_u',150))):
      md.ratio=min(1,hd/n0)
      dg=bpy.context.evaluated_depsgraph_get(); me=ob.evaluated_get(dg).to_mesh()
      me.calc_loop_triangles(); uvl=me.uv_layers.active.data; mw=np.array(ob.matrix_world)
      gname=[nm(g.name) for g in ob.vertex_groups]
      # map to kept ancestor
      bp={nm(b.name):(nm(b.parent.name) if b.parent else None) for b in arm.data.bones}
      def anc(n):
          while n and n not in IDX: n=bp.get(n)
          return IDX.get(n,0) if n else 0
      gm=[anc(g) for g in gname]
      mats=[ (m.name.split('_')[-1] if m else 'body') for m in me.materials]
      mats=[m.split('.')[0] for m in mats]
      vmap={};P=[];N=[];U=[];J=[];W=[];I=[]
      nmn=np.linalg.inv(mw[:3,:3]).T
      cn=me.corner_normals; uvr=[9,-9]
      for t in me.loop_triangles:
          k=mats[t.material_index]
          if k in DROP: continue
          x,y,w,h=slots.get(k,slots['equipment'])
          for li in t.loops:
              l=me.loops[li]; v=me.vertices[l.vertex_index]; uv=uvl[li].uv
              nn=nmn@np.array(cn[li].vector); nn=nn/(np.linalg.norm(nn) or 1)
              u0,v0=uv; uvr=[min(uvr[0],u0,v0),max(uvr[1],u0,v0)]
              u0=min(max(u0-math.floor(u0) if (u0<-.01 or u0>1.01) else u0,.002),.998);v0=min(max(v0-math.floor(v0) if (v0<-.01 or v0>1.01) else v0,.002),.998)
              uu=(x+u0*w)/1024; vv=(y+(1-v0)*h)/768
              key2=(l.vertex_index,round(uu,4),round(vv,4),tuple(np.round(nn,1)))
              i=vmap.get(key2)
              if i is None:
                  i=len(P); vmap[key2]=i
                  p=C@(mw@np.array([*v.co,1]))[:3]; P.append(p); N.append(C@nn); U.append((uu,vv))
                  ww={}
                  for g in v.groups: ww[gm[g.group]]=ww.get(gm[g.group],0)+g.weight
                  s=sorted(ww.items(),key=lambda a:-a[1])[:2] or [(0,1)]
                  if len(s)<2:s.append((s[0][0],0))
                  tot=s[0][1]+s[1][1] or 1
                  J.append((s[0][0],s[1][0])); W.append(s[0][1]/tot)
              I.append(i)
      P=np.array(P,np.float32)
      rr=[]
      for i in range(20):
          M=rest[i]; R=C@M[:3,:3]; R=R/np.linalg.norm(R,axis=0); rr+= [*R.flatten(),*(C@M[:3,3])]
      out['av'][key+ek]={'n':len(P),'tri':len(I)//3,'pos':put(P.flatten()),'nor':put((np.array(N)*127).astype(np.int8).flatten()),'uv':put((np.array(U)*65535).astype(np.uint16).flatten()),'j':put(np.array(J,np.uint8).flatten()),'w':put((np.array(W)*255).round().astype(np.uint8)),'i':put(np.array(I,np.uint16)),'rest':put(np.array(rr,np.float32))}
      print(key+ek,len(P),len(I)//3,'h',P[:,1].max(),'uv',uvr,mats,list(T))
      if key=='p1' and not ek: np.save('out/rest_p1.npy',np.array(rr).reshape(20,12))

json.dump(out,open('../src/av.json','w'),separators=(',',':')); open('../varlik/insan.bin','wb').write(blob); print(len(blob))
