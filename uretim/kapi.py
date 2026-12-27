# her modelin ön kapısı: yandan çokgen (z ileri, y yukarı), kabuk derinliği. t: 0 menteşe önde, 1 yukarı makas, 2 kayar
import numpy as np,json,cv2
from yan import izgara,PX
K={'astra':(.93,0,[(-.22,.30),(.83,.30),(.85,.90),(.17,1.355),(-.355,1.365)]),
'audi':(.95,0,[(-.17,.27),(.88,.27),(.90,.92),(.24,1.355),(-.25,1.375)]),
'dogan':(.84,0,[(-.21,.17),(.77,.17),(.78,.84),(.25,1.235),(-.30,1.235)]),
'murat':(.84,0,[(-.13,.28),(.80,.28),(.80,.84),(.46,1.235),(-.14,1.235)]),
'saratoga':(.90,0,[(-.15,.28),(1.05,.28),(1.05,.90),(.62,1.21),(-.15,1.21)]),
'ae86':(.84,0,[(-.66,.27),(.88,.27),(.90,.80),(.14,1.225),(-.55,1.225)]),
'z32':(.80,0,[(-.63,.22),(.54,.20),(.57,.72),(.02,1.105),(-.66,1.105),(-.79,.85),(-.79,.58)]),
'camaro':(.88,0,[(-.59,.22),(.62,.22),(.58,.86),(.12,1.195),(-.63,1.195)]),
'charger':(.97,0,[(-.41,.32),(.92,.32),(.94,.94),(.40,1.32),(-.37,1.32)]),
'evo':(.88,0,[(-.32,.28),(.77,.24),(.79,.84),(.28,1.275),(-.31,1.31)]),
'supra':(.83,0,[(-.57,.25),(.53,.25),(.63,.50),(.57,.80),(.02,1.135),(-.66,1.145),(-.72,.78),(-.69,.42)]),
'r34':(.92,0,[(-.54,.24),(.64,.24),(.73,.50),(.68,.84),(.14,1.215),(-.47,1.215),(-.66,.70),(-.63,.40)]),
'suv':(1.28,0,[(-.28,.48),(.86,.46),(.88,1.25),(.60,1.55),(.12,1.79),(-.37,1.85)]),
'pickup':(1.28,0,[(-.02,.44),(1.19,.44),(1.24,1.22),(.80,1.72),(-.06,1.72)]),
'spor':(.90,1,[(-.47,.20),(.86,.16),(.96,.76),(.60,.91),(.20,1.05),(-.50,1.08),(-.68,.50)]),
'amb':(1.25,0,[(.93,.42),(1.66,.42),(1.80,1.0),(1.78,1.30),(1.25,1.78),(.93,1.78)]),
'bus':(1.45,2,[(3.40,.28),(4.02,.28),(4.02,1.95),(3.86,2.42),(3.40,2.42)])}
O={};G=[]
for ad,(yb,t,p) in K.items():
    z=np.load(f'/tmp/yan_{ad}.npz'); D,z0,y1=z['D'],float(z['z0']),float(z['y1']); p=np.array(p,float); p[:,0]+={'amb':.02,'bus':.03,'ae86':.045,'camaro':.055}.get(ad,.05); c=p.mean(0); N=[]
    for i in range(len(p)):
        a,b=p[i],p[(i+1)%len(p)]; n=max(1,int(np.ceil(np.linalg.norm(b-a)/.16))); N+= [a+(b-a)*k/n for k in range(n)]
    def der(q,r=.035):
        v=c-q; v=v/np.linalg.norm(v); best=[]
        for k in (r,r+.03,r+.07,r+.12,r+.2):
            w=q+v*k; x=int((w[0]-z0)*PX); y=int((y1-w[1])*PX); d=D[max(0,y-2):y+3,max(0,x-2):x+3]; d=d[d>.35]
            if len(d): return float(np.median(d))
        return .8
    X=[der(q) for q in N]; X=[float(np.median([X[i-1],X[i],X[(i+1)%len(X)]])) for i in range(len(X))]
    O[ad]={'p':[[round(float(a),3),round(float(b),3)] for a,b in p],'n':[[round(float(q[0]),3),round(float(q[1]),3),round(x,3)] for q,x in zip(N,X)],'yb':yb,'t':t,'w':round(float(np.median(D[D>.35])),3)}
    i=izgara(z['C'],z0,y1,ad); q=np.array([((a-z0)*PX,(y1-b)*PX) for a,b in p],np.int32); cv2.polylines(i,[q],True,(255,0,0),2,cv2.LINE_AA)
    zc=int((c[0]-z0)*PX); i=i[:,max(0,zc-230):zc+230]; i=cv2.resize(i,(460,int(i.shape[0]*460/i.shape[1]))) if i.shape[1]!=460 else i; G.append(cv2.copyMakeBorder(i,0,max(0,560-i.shape[0]),0,0,cv2.BORDER_CONSTANT,value=(40,40,40))[:560])
    print(ad,O[ad]['w'],min(X),max(X))
json.dump(O,open('../src/kapi.json','w'),separators=(',',':'))
while len(G)%4: G.append(np.full_like(G[0],40))
R=[np.hstack([g[:max(300,360)] if n<12 else g[:420] for g in G[n:n+4]]) for n in range(0,len(G)-4,4)]; R=[r[:380] for r in R]+[np.hstack(G[-4:])]
cv2.imwrite('/tmp/kap.jpg',np.vstack(R),[1,90])
