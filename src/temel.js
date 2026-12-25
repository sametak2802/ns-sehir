// NS ŞEHİR — temel: ortak ışık, gölgelendirici parçaları, yükleyiciler, yardımcılar
import * as T from 'three';
export { T };
export const PI = Math.PI, TAU = PI * 2;
export const kis = (v, a, b) => v < a ? a : v > b ? b : v;
export const kar = (a, b, t) => a + (b - a) * t;
export const rst = (a = 1, b) => b === undefined ? Math.random() * a : a + Math.random() * (b - a);
export const sec = a => a[(Math.random() * a.length) | 0];
export const uz2 = (ax, az, bx, bz) => (ax - bx) * (ax - bx) + (az - bz) * (az - bz);
export const acFark = (a, b) => { let d = (a - b) % TAU; if (d > PI) d -= TAU; if (d < -PI) d += TAU; return d; };
export function tohum(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

export const HARITA = { x: -512, z: -420, boy: 1024 };
// Tüm malzemelerin paylaştığı uniform'lar (tek yerden güncellenir)
export const U = {
  uGunes: { value: new T.Vector3(.5, .7, .3) }, uGunesR: { value: new T.Color(3, 2.8, 2.4) },
  uGok: { value: new T.Color(.5, .6, .8) }, uYer: { value: new T.Color(.25, .23, .2) },
  uSis: { value: new T.Color(.6, .7, .8) }, uSisK: { value: .0022 }, uZenit: { value: new T.Color(.2, .4, .8) },
  uGece: { value: 0 }, uIslak: { value: 0 }, uZaman: { value: 0 }, uPoz: { value: 1 },
  uIsik: { value: null }, uGolge: { value: null }, uHarita: { value: new T.Vector3(HARITA.x, HARITA.z, 1 / HARITA.boy) },
  uFarP: { value: [new T.Vector4(), new T.Vector4()] }, uFarY: { value: [new T.Vector3(0, 0, 1), new T.Vector3(0, 0, 1)] },
  uFlasP: { value: [new T.Vector4(), new T.Vector4()] }, uFlasR: { value: [new T.Color(), new T.Color()] },
  uDizi: { value: null }, uYaprak: { value: null },
};
export const ISIK = /* glsl */`
precision highp float; precision highp sampler2DArray;
uniform vec3 uGunes,uGunesR,uGok,uYer,uSis,uZenit,uHarita; uniform float uSisK,uGece,uIslak,uZaman,uPoz;
uniform sampler2D uIsik,uGolge; uniform vec4 uFarP[2]; uniform vec3 uFarY[2]; uniform vec4 uFlasP[2]; uniform vec3 uFlasR[2];
vec3 gokRengi(vec3 d){ float y=max(d.y,0.); vec3 c=mix(uSis,uZenit,1.-exp(-y*3.2)); float g=max(dot(d,uGunes),0.); c+=uGunesR*(pow(g,64.)*.10+pow(g,6.)*.035); return c; }
vec3 isikla(vec3 alb,vec3 n,vec3 wp,vec3 bak,float ao,float golgeK,out vec3 lamba){
  vec2 m=(wp.xz-uHarita.xy)*uHarita.z; float g=1.;
  if(golgeK>.0){ vec2 mk=m-uGunes.xz/max(uGunes.y,.15)*max(wp.y-.2,0.)*uHarita.z; g=1.-texture(uGolge,mk).r*golgeK; }
  vec3 isik=mix(uYer,uGok,n.y*.5+.5)*ao+uGunesR*(max(dot(n,uGunes),0.)*g);
  lamba=texture(uIsik,m).rgb*(uGece*exp(-max(wp.y-3.5,0.)*.16)); isik+=lamba*(2.6*(.62+.38*n.y))*mix(ao,1.,.5);
  for(int i=0;i<2;i++){ if(uFarP[i].w>0.){ vec3 d=wp-uFarP[i].xyz; float r=length(d); d/=r; float k=smoothstep(.80,.97,dot(d,uFarY[i])); isik+=vec3(1.,.93,.78)*(k*uFarP[i].w*max(dot(n,-d)*.7+.3,0.)*34./(12.+r*r*.09)); }
    if(uFlasP[i].w>0.){ vec3 d=uFlasP[i].xyz-wp; float r2=dot(d,d); isik+=uFlasR[i]*(uFlasP[i].w*max(dot(n,normalize(d))*.6+.4,0.)/(1.+r2*.06)); } }
  return alb*isik;
}
vec4 bitir(vec3 c,vec3 wp){ float d=distance(wp,cameraPosition)*uSisK; float s=1.-exp(-d*d); vec3 dir=normalize(wp-cameraPosition); vec3 sc=uSis+uGunesR*pow(max(dot(dir,uGunes),0.),8.)*.05; c=mix(c,sc,s); c*=uPoz; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); return vec4(sqrt(clamp(c,0.,1.)),1.); }
float rast(vec2 p){ p=fract(p*vec2(.1031,.1030)); p+=dot(p,p.yx+33.33); return fract((p.x+p.y)*p.x); }
`;
const uni = (ek = {}) => Object.assign({}, U, ek);

// ---- Şehir malzemesi: tek doku dizisi, tek program (binalar + yollar + sabit eşyalar)
export const sehirMlz = new T.ShaderMaterial({
  uniforms: uni(), vertexShader: /* glsl */`
  in vec2 kat; in vec4 renk; out vec2 vUv; flat out vec2 vKat; out vec4 vRenk; out vec3 vN,vP;
  void main(){ vec4 p=vec4(position,1.); vec3 n=normal;
  #ifdef USE_INSTANCING
    p=instanceMatrix*p; n=mat3(instanceMatrix)*n;
  #endif
  vec4 w=modelMatrix*p; vP=w.xyz; vN=n; vUv=uv; vKat=kat; vRenk=renk; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: ISIK + /* glsl */`
  uniform sampler2DArray uDizi; in vec2 vUv; flat in vec2 vKat; in vec4 vRenk; in vec3 vN,vP; out vec4 cik;
  float cizgi(float x,float c,float w,float aa){ return 1.-smoothstep(w-aa,w+aa,abs(x-c)); }
  void main(){
    int tip=int(vKat.y+.5); vec2 uv=vUv; float yol=0.; vec3 n=normalize(vN); vec3 emis=vec3(0.);
    if(tip>=8) uv=vP.xz*.11;
    vec4 t=texture(uDizi,vec3(uv,vKat.x)); vec3 alb=t.rgb*t.rgb; vec3 tint=vRenk.rgb*vRenk.rgb;
    if(tip>=8){ // yol çizgileri: hesapla çizilir, ek üçgen yok
      float a=vUv.x,b=vUv.y,L=vRenk.r*255.*2.; float aa=clamp(fwidth(a)+fwidth(b),.015,1.2); float e=min(b,L-b); float k=0.; vec3 kr=vec3(.75);
      float orta=step(6.5,e);
      if(tip==8){ float s=max(cizgi(a,-.16,.06,aa),cizgi(a,.16,.06,aa)); k=s*orta; if(s>.01) kr=vec3(.80,.50,.05); float d=step(.5,fract(b/7.)); k=max(k,max(cizgi(a,-3.9,.07,aa),cizgi(a,3.9,.07,aa))*d*orta); k=max(k,max(cizgi(a,-7.7,.07,aa),cizgi(a,7.7,.07,aa))*orta*.8); }
      else { float d=step(.45,fract(b/6.)); k=cizgi(a,0.,.07,aa)*d*orta; if(k>.01) kr=vec3(.8,.62,.2); }
      float yari=tip==8?8.4:5.; float zeb=step(1.6,e)*step(e,4.6)*step(abs(a),yari)*smoothstep(.5-aa*.8,.5+aa*.8,abs(fract(a/1.1)-.5)*2.); k=max(k,zeb*.85);
      float gelen=(b<L-b)?-a:a; // sağdan akış: duran şeridin çizgisi
      k=max(k,cizgi(e,5.5,.22,aa)*step(.2,gelen)*step(gelen,yari));
      k*=1./(1.+aa*1.2); k*=.45+.9*t.g*2.; alb=mix(alb,kr*(.55+t.g),clamp(k,0.,.9)); tint=vec3(1.); yol=1.;
      float iz=exp(-pow(abs(abs(abs(a)-2.)-.8)*1.6,2.)); alb*=1.55*(1.-.2*iz);
    }
    alb*=tint; float ao=tip>=8?1.:vRenk.a;
    vec3 V=normalize(cameraPosition-vP); vec3 lam;
    vec3 c=isikla(alb,n,vP,V,ao,n.y>.5?1.:0.,lam);
    if(tip>=1&&tip<=5){
      vec2 h=tip==1?vec2(2.):tip==2?vec2(6.):tip==3?vec2(4.,8.):tip==4?vec2(6.,2.):vec2(1.);
      vec2 huc=floor(vUv*h); float r=rast(huc+floor(vP.xz*.004)*7.); float yan=step(tip==5?.18:tip==1?.52:.60,r); float r2=rast(huc*1.7+3.1);
      vec3 ic=mix(vec3(1.,.62,.28),vec3(.72,.86,1.),step(tip==1?.86:.45,r2))*(.35+r2*.65); 
      vec3 R=reflect(-V,n); float f=.10+.75*pow(1.-max(dot(V,n),0.),3.); c=mix(c,gokRengi(R)*.9,t.a*f*(1.-yan*uGece*.7));
      emis+=ic*(t.a*t.a*yan*uGece*(tip==5?1.5:.85)*(.25+dot(t.rgb,vec3(1.1))));
    } else if(tip==6){ emis+=t.rgb*t.rgb*t.a*(.25+uGece*2.6); }
    else if(tip==7){ emis+=t.rgb*t.rgb*tint*(.15+uGece*1.1); }
    if(n.y>.5&&vP.y<.6){ // ıslak zemin yansıması
      float su=uIslak*(yol>.5||tip==0?1.:.4)*smoothstep(.25,.62,texture(uDizi,vec3(vP.xz*.023,4.)).r+uIslak*.18);
      if(su>.01){ float f=.06+.8*pow(1.-max(V.y,0.),4.); c=c*(1.-.45*su)+gokRengi(reflect(-V,vec3(0.,1.,0.)))*f*su; c+=lam*su*(.55+f*1.3); }
    }
    cik=bitir(c+emis,vP);
  }`, glslVersion: T.GLSL3 });

// ---- Yaprak / bitki
export const yaprakMlz = new T.ShaderMaterial({
  uniforms: uni(), side: T.DoubleSide, glslVersion: T.GLSL3, vertexShader: /* glsl */`
  uniform float uZaman; in vec4 renk; out vec2 vUv; out vec3 vN,vP; out vec4 vRenk;
  void main(){ vec4 w=modelMatrix*vec4(position,1.); w.xz+=sin(uZaman*1.3+w.x*.4+w.z*.3)*.06*renk.a*vec2(1.,.6); vP=w.xyz; vN=normal; vUv=uv; vRenk=renk; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: ISIK + /* glsl */`
  uniform sampler2D uYaprak; in vec2 vUv; in vec3 vN,vP; in vec4 vRenk; out vec4 cik;
  void main(){ vec4 t=texture(uYaprak,vUv); if(t.a<.42) discard; vec3 lam; vec3 V=normalize(cameraPosition-vP); vec3 n=normalize(vN);
    vec3 alb=t.rgb*t.rgb; alb=mix(vec3(dot(alb,vec3(.33))),alb,.72)*vec3(1.05,.92,.85)*vRenk.rgb; vec3 c=isikla(alb,n,vP,V,.55+.45*n.y,.0,lam); c+=alb*uGunesR*max(dot(-V,uGunes),0.)*.35; cik=bitir(c,vP); }` });

// ---- Araç gövdesi (InstancedMesh): iRenk.rgb boya, iRenk.w hasar
const instKafa = /* glsl */`in vec4 iRenk; out vec2 vUv; out vec3 vN,vP,vL; out vec4 vRenk;
  void main(){ vec4 w=modelMatrix*(instanceMatrix*vec4(position,1.)); vL=position; vP=w.xyz; vN=mat3(instanceMatrix)*normal; vUv=uv; vRenk=iRenk; gl_Position=projectionMatrix*viewMatrix*w; }`;
export function aracMlz(tex, ek = {}) {
  return new T.ShaderMaterial({ uniforms: uni({ uTex: { value: tex }, uParlak: { value: ek.parlak ?? 1 } }), glslVersion: T.GLSL3, side: ek.cift ? T.DoubleSide : T.FrontSide, vertexShader: instKafa, fragmentShader: ISIK + /* glsl */`
  uniform sampler2D uTex; uniform float uParlak; in vec2 vUv; in vec3 vN,vP,vL; in vec4 vRenk; out vec4 cik;
  void main(){ vec4 t=texture(uTex,vUv); vec3 n=normalize(vN); vec3 V=normalize(cameraPosition-vP); vec3 lam;
    float has=vRenk.w; vec3 b=t.rgb*t.rgb; float parla=t.a; vec3 alb=mix(b,b*vRenk.rgb*1.25,t.a);
    float kir=step(.62,rast(floor(vL.xz*9.+vL.y*5.)))*clamp(has*1.4-.2,0.,1.); alb*=1.-.6*kir; alb=mix(alb,vec3(.012),smoothstep(.96,1.,has));
    vec3 c=isikla(alb,n,vP,V,.55+.45*smoothstep(-.6,.6,n.y+vL.y*.6),.85,lam);
    vec3 R=reflect(-V,n); float ndv=max(dot(V,n),0.); float cam=(1.-t.a)*(1.-smoothstep(.03,.12,dot(b,vec3(.333))))*step(.55,vL.y);
    float f=(mix(.05,.13,max(parla,cam))+.75*pow(1.-ndv,4.))*uParlak*(1.-has*.75);
    vec3 yans=R.y>0.?gokRengi(R):mix(uSis,uYer*.35,min(-R.y*5.,1.)); yans+=lam*.8*smoothstep(.2,.9,R.y);
    c=mix(c,yans,f*max(parla,cam)*.85+f*.12); c+=uGunesR*pow(max(dot(R,uGunes),0.),90.)*.7*max(parla,cam)*(1.-has);
    cik=bitir(c,vP); }` });
}

// ---- İnsanlar: kemik paleti dokusundan, örnekli çizim (işlemci yükü sıfıra yakın)
export function insanMlz(tex, palet, w, h) {
  return new T.ShaderMaterial({ uniforms: uni({ uTex: { value: tex }, uPal: { value: palet } }), glslVersion: T.GLSL3, side: T.DoubleSide, vertexShader: /* glsl */`
  precision highp sampler2D; uniform sampler2D uPal; in vec2 kemik; in float agir; in vec4 iKare; in vec4 iRenk; out vec2 vUv; out vec3 vN,vP; out vec4 vRenk;
  mat4 K(float b,float f){ int x=int(b+.5)*3,y=int(f+.5); vec4 a=texelFetch(uPal,ivec2(x,y),0),c=texelFetch(uPal,ivec2(x+1,y),0),d=texelFetch(uPal,ivec2(x+2,y),0); return transpose(mat4(a,c,d,vec4(0.,0.,0.,1.))); }
  void main(){ mat4 A=K(kemik.x,iKare.x)*agir+K(kemik.y,iKare.x)*(1.-agir); if(iKare.z>.01) A=A*(1.-iKare.z)+(K(kemik.x,iKare.y)*agir+K(kemik.y,iKare.y)*(1.-agir))*iKare.z;
    mat4 M=instanceMatrix*A; vec4 w=M*vec4(position,1.); vP=w.xyz; vN=mat3(M)*normal; vUv=uv; vRenk=iRenk; gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: ISIK + /* glsl */`
  uniform sampler2D uTex; in vec2 vUv; in vec3 vN,vP; in vec4 vRenk; out vec4 cik;
  void main(){ vec4 t=texture(uTex,vUv); if(t.a<.45) discard; vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec3 V=normalize(cameraPosition-vP); vec3 lam;
    vec3 alb=t.rgb*t.rgb*vRenk.rgb*1.15; vec3 c=isikla(alb,n,vP,V,.8,.85,lam); c+=alb*(uGok*.5+lam)*pow(1.-max(dot(n,V),0.),3.)*1.2; c+=vec3(1.,.15,.1)*vRenk.w*.5; cik=bitir(c,vP); }` });
}

// ---- Işık huzmesi / parçacık / işaretçi (toplamalı, tek çizim)
export class Pul { // kameraya dönük kareler
  constructor(n, toplam) {
    this.n = n; const g = this.geo = new T.InstancedBufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.p = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(T.DynamicDrawUsage); this.r = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(T.DynamicDrawUsage); this.t = new T.InstancedBufferAttribute(new Float32Array(n * 2), 2).setUsage(T.DynamicDrawUsage);
    g.setAttribute('iP', this.p); g.setAttribute('iR', this.r); g.setAttribute('iT', this.t); g.instanceCount = 0;
    const m = new T.ShaderMaterial({ uniforms: uni(), glslVersion: T.GLSL3, transparent: true, depthWrite: false, blending: toplam ? T.CustomBlending : T.NormalBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor,
      vertexShader: `in vec4 iP,iR; in vec2 iT; out vec2 vK; out vec4 vR; out vec3 vP; flat out float vT;
      void main(){ vec4 v=viewMatrix*vec4(iP.xyz,1.); float c=cos(iT.y),s=sin(iT.y); vec2 q=position.xy; vK=q; q=vec2(q.x*c-q.y*s,q.x*s+q.y*c); v.xy+=q*iP.w; v.z+=iT.x>1.5?0.:.25; vR=iR; vP=iP.xyz; vT=iT.x; gl_Position=projectionMatrix*v; }`,
      fragmentShader: ISIK + `in vec2 vK; in vec4 vR; in vec3 vP; flat in float vT; out vec4 cik;
      void main(){ float d=length(vK); if(d>1.) discard; float a; 
        if(vT<.5){ a=pow(1.-d,2.2); a+=pow(max(1.-d*3.,0.),2.)*1.5; }           // ışık parlaması
        else { float n=rast(floor(vK*3.+vR.w*9.)+vP.xz)*.35; a=smoothstep(1.,.25,d+n*.6); } // duman
        float sis=exp(-pow(distance(vP,cameraPosition)*uSisK*.8,2.));
        ${toplam ? 'cik=vec4(vR.rgb*a*vR.w*sis,1.);' : 'vec3 c=vR.rgb*(uGok+uGunesR*.4+texture(uIsik,(vP.xz-uHarita.xy)*uHarita.z).rgb*uGece); c=c/(c+.6); cik=vec4(sqrt(c),a*vR.w);'} }` });
    this.mesh = new T.Mesh(g, m); this.mesh.frustumCulled = false; this.mesh.renderOrder = toplam ? 6 : 5; this.i = 0;
  }
  bas() { this.i = 0; }
  koy(x, y, z, b, r, g, bl, a, tip = 0, don = 0) { const i = this.i; if (i >= this.n) return; this.i++; const p = this.p.array, c = this.r.array, t = this.t.array; p[i * 4] = x; p[i * 4 + 1] = y; p[i * 4 + 2] = z; p[i * 4 + 3] = b; c[i * 4] = r; c[i * 4 + 1] = g; c[i * 4 + 2] = bl; c[i * 4 + 3] = a; t[i * 2] = tip; t[i * 2 + 1] = don; }
  son() { this.geo.instanceCount = this.i; for (const [a, k] of [[this.p, 4], [this.r, 4], [this.t, 2]]) { a.clearUpdateRanges(); a.addUpdateRange(0, Math.max(1, this.i) * k); a.needsUpdate = true; } }
}

// ---- Geometri toplayıcı (şehir parçaları)
export class Yigin {
  constructor() { this.p = []; this.n = []; this.u = []; this.k = []; this.c = []; this.i = []; this.v = 0; }
  // dörtgen: a sol-alt, b sağ-alt, c sağ-üst, d sol-üst
  dort(a, b, c, d, n, uv, kat, tip, r, ao = [1, 1, 1, 1]) {
    for (const [j, q] of [[0, a], [1, b], [2, c], [3, d]]) { this.p.push(q[0], q[1], q[2]); this.n.push(n[0], n[1], n[2]); this.u.push(uv[j * 2], uv[j * 2 + 1]); this.k.push(kat, tip); this.c.push(r[0], r[1], r[2], ao[j]); }
    const v = this.v; this.i.push(v, v + 1, v + 2, v, v + 2, v + 3); this.v += 4;
  }
  yer(x0, z0, x1, z1, y, kat, tip, r, ol = 8, ao) { this.dort([x0, y, z1], [x1, y, z1], [x1, y, z0], [x0, y, z0], [0, 1, 0], [x0 / ol, z1 / ol, x1 / ol, z1 / ol, x1 / ol, z0 / ol, x0 / ol, z0 / ol], kat, tip, r, ao); }
  kutu(x0, y0, z0, x1, y1, z1, kat, tip, r, ol = 4, ust = kat, ao0 = .6) {
    const uv = (w, h) => [0, h / ol, w / ol, h / ol, w / ol, 0, 0, 0], dx = x1 - x0, dy = y1 - y0, dz = z1 - z0, A = [ao0, ao0, 1, 1];
    this.dort([x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1], [0, 0, 1], uv(dx, dy), kat, tip, r, A);
    this.dort([x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0], [0, 0, -1], uv(dx, dy), kat, tip, r, A);
    this.dort([x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1], [1, 0, 0], uv(dz, dy), kat, tip, r, A);
    this.dort([x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0], [-1, 0, 0], uv(dz, dy), kat, tip, r, A);
    this.dort([x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0], [0, 1, 0], uv(dx, dz), ust, 0, r);
  }
  silindir(x, y0, z, y1, r0, r1, kat, r, n = 6, ex = 0, ez = 0) {
    for (let i = 0; i < n; i++) { const a = i / n * TAU, b = (i + 1) / n * TAU, m = (a + b) / 2;
      this.dort([x + Math.sin(a) * r0, y0, z + Math.cos(a) * r0], [x + Math.sin(b) * r0, y0, z + Math.cos(b) * r0], [x + ex + Math.sin(b) * r1, y1, z + ez + Math.cos(b) * r1], [x + ex + Math.sin(a) * r1, y1, z + ez + Math.cos(a) * r1], [Math.sin(m), 0, Math.cos(m)], [i / n, (y1 - y0) / 2, (i + 1) / n, (y1 - y0) / 2, (i + 1) / n, 0, i / n, 0], kat, 0, r, [.7, .7, 1, 1]); }
  }
  geo(yaprak) {
    const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(this.p), 3));
    g.setAttribute('normal', new T.BufferAttribute(new Int8Array(this.n.map(v => Math.round(v * 127))), 3, true)); g.setAttribute('uv', new T.BufferAttribute(new Float32Array(this.u), 2));
    if (!yaprak) g.setAttribute('kat', new T.BufferAttribute(new Uint8Array(this.k), 2)); g.setAttribute('renk', new T.BufferAttribute(new Uint8Array(this.c.map(v => Math.round(kis(v, 0, 1) * 255))), 4, true));
    g.setIndex(this.v > 65535 ? new T.BufferAttribute(new Uint32Array(this.i), 1) : new T.BufferAttribute(new Uint16Array(this.i), 1)); g.computeBoundingSphere(); g.computeBoundingBox(); return g;
  }
}

// ---- Yükleyiciler
const V = 'varlik/', EK = '?v=' + (typeof SURUM === 'undefined' ? '1' : SURUM);
export const ikili = async a => { const r = await fetch(V + a + EK); if (!r.ok) throw new Error(a + ' ' + r.status); return r.arrayBuffer(); };
const resim = a => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error(a)); i.src = V + a + EK; });
export async function doku(a, aniso = 2) { const t = new T.Texture(await resim(a)); t.flipY = false; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = aniso; t.premultiplyAlpha = false; t.colorSpace = T.NoColorSpace; t.needsUpdate = true; return t; }
export async function diziDoku(O, aniso) { // sehir.jpg 8x4 kat → 2D dizi; maske alfa kanalına
  const [a, m] = await Promise.all([resim('sehir.jpg'), resim('sehir_m.jpg')]); const c = document.createElement('canvas'); c.width = c.height = O; const x = c.getContext('2d', { willReadFrequently: true }); const veri = new Uint8Array(O * O * 4 * 32); const S = a.width / 8, M = m.width / 8;
  for (let i = 0; i < 32; i++) { const sx = i % 8, sy = i >> 3; x.drawImage(m, sx * M, sy * M, M, M, 0, 0, O, O); const mk = x.getImageData(0, 0, O, O).data; const kop = new Uint8Array(O * O); for (let k = 0; k < O * O; k++) kop[k] = mk[k * 4]; x.drawImage(a, sx * S, sy * S, S, S, 0, 0, O, O); const d = x.getImageData(0, 0, O, O).data; const o = i * O * O * 4; veri.set(d, o); for (let k = 0; k < O * O; k++) veri[o + k * 4 + 3] = kop[k]; if (i % 6 === 5) await new Promise(r => setTimeout(r)); }
  const t = new T.DataArrayTexture(veri, O, O, 32); t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; t.onUpdate = null; }; return t;
}
