import bpy,json,math,sys
import numpy as np
sys.argv=['x']
exec(open('an2.py').read().split("CL=[")[0])
from mathutils import Matrix
A=json.load(open('out/an_once.json')); raw=open('out/hareket_once.bin','rb').read(); K=sum(k['n'] for k in A['klip']); Q0=np.frombuffer(raw,np.int16,K*20*4).reshape(K,20,4); P0=np.frombuffer(raw,np.int16,K*3,K*20*8).reshape(K,3)
YE=[('cool','m_gestic_talk_cool',9,11),('heye','m_gestic_talk_excited_01',7,9),('dinle','m_gestic_listen_neutral_01',10,10),('gul','m_gestic_laugh_loud',6,6),('omuz','m_gestic_shrug_01',5,9),('goster','m_gestic_presentation_right_01',7,7),('dusun','m_gestic_thoughtful_01',8,7),('ic','m_drink_idle',12,11),('rahat','m_sit_chair_idle_relaxed_01',18,14),
('fkonus','f_gestic_talk_neutral_01',8,14),('fcool','f_gestic_talk_cool',9,10),('fkizgin','f_gestic_talk_angry_01',8,10),('fdinle','f_gestic_listen_neutral_01',10,10),('fgul','f_gestic_laugh_loud',6,6),('fomuz','f_gestic_shrug_01',5,9),('fgoster','f_gestic_presentation_right_01',7,7),('fdusun','f_gestic_thoughtful_01',8,7),('fic','f_drink_idle',12,11),('fotur','f_sit_chair_idle_neutral_01',18,14),('ftelefon','f_cell_phone_talk_01',10,11)]
from mathutils import Quaternion
QQ=[Q0];PP=[P0];bas=K
for ad,f,step,sn in YE:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.fbx(filepath=f'raw/anim/{f}.max.fbx')
    a=[o for o in bpy.context.scene.objects if o.type=='ARMATURE'][0]; s=bpy.context.scene; act=a.animation_data.action; last=int(act.frame_range[1]); son=min(last,1+int(sn*30)); Q=[];P=[]
    for fr in range(1,son,step):
        s.frame_set(fr); q=np.zeros((20,4))
        for b in a.pose.bones:
            n=nm(b.name)
            if n in IDX:
                M=np.array(a.matrix_world@b.matrix)[:3,:3]; M=M/np.linalg.norm(M,axis=0); M=C@M; u=Matrix(M.tolist()).to_quaternion(); q[IDX[n]]=[u.x,u.y,u.z,u.w]
                if n=='Pelvis': p=C@np.array((a.matrix_world@b.matrix).translation)
        Q.append(q);P.append(p)
    Q=np.array(Q);P=np.array(P)
    if son<last: # döngü: son 1 sn başa karışır
        m=max(2,int(30/step))
        for i in range(m):
            t=(i+1)/(m+1); j=len(Q)-m+i
            for b in range(20):
                x,y=Q[j,b],Q[0,b]; y=y if x@y>=0 else -y; z=x*(1-t)+y*t; Q[j,b]=z/np.linalg.norm(z)
            P[j]=P[j]*(1-t)+P[0]*t
    for i in range(1,len(Q)):
        for b in range(20):
            if Q[i,b]@Q[i-1,b]<0: Q[i,b]*=-1
    A['klip'].append({'ad':ad,'bas':bas,'n':len(Q),'fps':30/step,'hiz':0,'loop':ad not in('omuz','fomuz')}); bas+=len(Q); QQ.append((Q*32767).round().astype(np.int16)); PP.append((P*8000).round().astype(np.int16)); print(ad,len(Q),last,P[0].round(2))
Q=np.concatenate(QQ);P=np.concatenate(PP); open('../varlik/hareket.bin','wb').write(Q.tobytes()+P.tobytes()); json.dump(A,open('../src/an.json','w'),separators=(',',':')); print('kare',K,'->',len(Q))
