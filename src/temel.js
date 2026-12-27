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
  uDizi: { value: null }, uYaprak: { value: null }, uVitrin: { value: null }, uGolge2: { value: null }, uYakin: { value: new T.Vector3(1e6, 1e6, .01) },
};
export const DEF = {}; // HAFIF: TV ve zayıf ekran kartı sürümü
// ton + kontrast + doygunluk: bütün boyalarda aynı
export const RENK_G = 'vec3 RENK(vec3 c){ c=clamp((c*(2.51*c+.03))/(c*(2.43*c+.59)+.14),0.,1.); c=sqrt(c); c=mix(c,c*c*(3.-2.*c),.40); float l=dot(c,vec3(.3,.59,.11)); return mix(vec3(l),c,.98); }\n';
export const ISIK = /* glsl */`
#ifdef HAFIF
precision mediump float; precision mediump int; precision mediump sampler2DArray;
#else
precision highp float; precision highp sampler2DArray;
#endif
uniform vec3 uGunes,uGunesR,uGok,uYer,uSis,uZenit; uniform highp vec3 uHarita; uniform highp float uSisK,uZaman; uniform float uGece,uIslak,uPoz;
uniform sampler2D uIsik,uGolge,uGolge2; uniform highp vec3 uYakin; uniform highp vec4 uFarP[2]; uniform vec3 uFarY[2]; uniform highp vec4 uFlasP[2]; uniform vec3 uFlasR[2];
float golgeOku(highp vec2 pr){ highp vec2 y=(pr-uYakin.xy)*uYakin.z; highp vec2 k=abs(y-.5); float u=max(float(k.x),float(k.y)),n=smoothstep(.5,.44,u),g=0.; if(n<1.) g=textureLod(uGolge,(pr-uHarita.xy)*uHarita.z,0.).r; if(n>0.) g=mix(g,textureLod(uGolge2,y,0.).r,n); return g; }
#ifdef HAFIF
vec3 gokRengi(vec3 d){ float y=max(d.y,0.); vec3 c=mix(uSis,uZenit,min(y*(2.4-1.5*y),1.)); float g=max(dot(d,uGunes),0.); g*=g; g*=g; return c+uGunesR*(g*g*.05); }
#else
vec3 gokRengi(vec3 d){ float y=max(d.y,0.); vec3 c=mix(uSis,uZenit,1.-exp(-y*3.2)); float g=max(dot(d,uGunes),0.); c+=uGunesR*(pow(g,64.)*.10+pow(g,6.)*.035); return c; }
#endif
vec3 ekIsik(vec3 n,highp vec3 wp){ vec3 s=vec3(0.);
  for(int i=0;i<2;i++){ if(uFarP[i].w>0.){ highp vec3 d=wp-uFarP[i].xyz; highp float r=length(d); if(r<70.){ vec3 y=d/r; float k=smoothstep(.80,.97,dot(y,uFarY[i])); s+=vec3(1.,.93,.78)*(k*uFarP[i].w*max(dot(n,-y)*.7+.3,0.)*34./(12.+r*r*.09)); } }
    if(uFlasP[i].w>0.){ highp vec3 d=uFlasP[i].xyz-wp; highp float r2=dot(d,d); if(r2<2500.) s+=uFlasR[i]*(uFlasP[i].w*max(dot(n,normalize(d))*.6+.4,0.)/(1.+r2*.06)); } } return s; }
vec3 isikGolge(vec3 alb,vec3 n,highp vec3 wp,float ao,float g,vec3 lamba){ // gölge ve lamba dışarıdan (hafif sürümde köşe başına)
  vec3 isik=mix(uYer,uGok,n.y*.5+.5)*ao+uGunesR*(max(dot(n,uGunes),0.)*g); isik+=lamba*(2.6*(.62+.38*n.y))*mix(ao,1.,.5); return alb*(isik+ekIsik(n,wp)); }
vec3 isikla(vec3 alb,vec3 n,highp vec3 wp,vec3 bak,float ao,float golgeK,out vec3 lamba){
  highp vec2 m=(wp.xz-uHarita.xy)*uHarita.z; float g=1.;
  if(golgeK>.0) g=1.-golgeOku(wp.xz-uGunes.xz/max(uGunes.y,.15)*max(wp.y-.2,0.))*golgeK;
  lamba=vec3(0.); if(uGece>.01) lamba=texture(uIsik,m).rgb*(uGece*exp(-max(float(wp.y)-3.5,0.)*.16));
  return isikGolge(alb,n,wp,ao,g,lamba);
}
` + RENK_G + `vec4 bitir(vec3 c,highp vec3 wp){
#ifdef HAFIF
  highp vec3 e=(wp-cameraPosition)*uSisK; float d=min(dot(e,e),40.); c=mix(uSis,c,1./(1.+d+.6*d*d)); c*=uPoz;
#else
  float d=distance(wp,cameraPosition)*uSisK; float s=1.-exp(-d*d); vec3 dir=normalize(wp-cameraPosition); float yk=exp(-max(wp.y-20.,0.)*.004); vec3 sc=uSis+uGunesR*pow(max(dot(dir,uGunes),0.),8.)*.06; c=mix(c,sc,s*mix(.82,1.,yk)); c*=uPoz;
#endif
#ifdef HDR
  return vec4(c,1.);
#else
  return vec4(RENK(c),1.);
#endif
}
float rast(highp vec2 p){ highp vec2 q=fract(p*vec2(.1031,.1030)); q+=dot(q,q.yx+33.33); return fract((q.x+q.y)*q.x); }
`;
// köşe gölgelendiricisinde lamba + gölge (hafif sürüm)
const KOSE = /* glsl */`
#ifdef HAFIF
uniform mediump vec3 uGunes; uniform highp vec3 uHarita; uniform sampler2D uIsik,uGolge; uniform mediump float uGece; out mediump vec4 vLam;
void koseIsik(vec3 wp){ vec2 m=(wp.xz-uHarita.xy)*uHarita.z; float h=max(wp.y-.2,0.); vLam=vec4(0.); if(uGece>.01) vLam.rgb=textureLod(uIsik,m,0.).rgb*(uGece*exp(-max(wp.y-3.5,0.)*.16)); vLam.a=1.-textureLod(uGolge,m-uGunes.xz/max(uGunes.y,.15)*h*uHarita.z,0.).r*.85; }
#else
void koseIsik(vec3 wp){}
#endif
`;
const uni = (ek = {}) => Object.assign({}, U, ek);
// ===== TURBO: TV için boyama. Işık hesabı köşelerde yapılır; piksel başına bir doku + sis kalır
const TV_K = KOSE + /* glsl */`
uniform mediump vec3 uGunesR,uGok,uYer,uSis,uZenit; uniform highp vec4 uFarP[2]; uniform mediump vec3 uFarY[2]; uniform highp vec4 uFlasP[2]; uniform mediump vec3 uFlasR[2];
vec3 kIsik(vec3 n,vec3 wp,float ao){ vec3 s=mix(uYer,uGok,n.y*.5+.5)*ao+uGunesR*(max(dot(n,uGunes),0.)*vLam.a)+vLam.rgb*(2.6*(.62+.38*n.y)*mix(ao,1.,.5));
  for(int i=0;i<2;i++){ if(uFarP[i].w>0.){ vec3 d=wp-uFarP[i].xyz; float r=length(d); d/=r; s+=vec3(1.,.93,.78)*(smoothstep(.80,.97,dot(d,uFarY[i]))*uFarP[i].w*max(dot(n,-d)*.7+.3,0.)*34./(12.+r*r*.09)); } if(uFlasP[i].w>0.){ vec3 d=uFlasP[i].xyz-wp; float r2=dot(d,d); s+=uFlasR[i]*(uFlasP[i].w*max(dot(n,normalize(d))*.6+.4,0.)/(1.+r2*.06)); } } return s; }
`;
const TV_P = /* glsl */`
precision mediump float; precision mediump int; precision mediump sampler2DArray;
uniform vec3 uGunes,uGunesR,uGok,uYer,uSis,uZenit; uniform highp vec3 uHarita; uniform highp float uSisK; uniform float uGece,uIslak,uPoz;
` + RENK_G + `vec4 bitir(vec3 c,highp vec3 wp){ highp vec3 e=(wp-cameraPosition)*uSisK; float d=min(dot(e,e),40.); c=mix(uSis,c,1./(1.+d+.6*d*d))*uPoz; return vec4(RENK(c),1.); }
`;

// ---- Dükkân içleri: camın arkasında hesapla kurulan oda, tek kareden derinlikli bakış (uretim/vitrin.py ile çizildi)
const VITRIN = /* glsl */`
  uniform sampler2D uVitrin;
  vec3 vitrin(highp vec2 uv,int ic,highp vec3 p,vec2 N){ highp vec3 d=p-cameraPosition; vec2 gv=vec2(dFdx(uv.y),dFdy(uv.y)); bool uz=ic>=8; highp float v0=uz?.015:.234,b=uz?2.062:3.077;
    highp vec3 r=vec3((d.x*N.y-d.z*N.x)*.25,d.y*.2247*b,abs(dot(d.xz,N))*.2),q=vec3(fract(uv.x)*2.-1.,1.-(uv.y-v0)*b,0.); r.x=abs(r.x)<1e-5?1e-5:r.x; r.y=abs(r.y)<1e-5?1e-5:r.y; // N: duvarın yönü; ölçü sabit (8 m), türev kullanılmaz ki kenarlar tırtıklanmasın
    highp vec2 k=(sign(r.xy)-q.xy)/r.xy; q+=r*min(min(k.x,k.y),1./max(r.z,1e-4)); q.xy*=6.111/(6.111+q.z*5.);
    int t=ic-1; highp vec2 a=(vec2(float(t&1),float(t>>1))+clamp(vec2(q.x*.5+.5,.5-q.y*.5),vec2(.003,.006),vec2(.997,.994)))*vec2(.5,1./6.);
    vec3 c=textureLod(uVitrin,a,clamp(log2(float(length(gv))*(uz?412.:615.)),0.,4.)).rgb; return c*c; }
`;
// ---- Şehir malzemesi: tek doku dizisi, tek program (binalar + yollar + sabit eşyalar)
export const sehirMlz = new T.ShaderMaterial({ defines: DEF,
  uniforms: uni(), vertexShader: /* glsl */`
#ifdef TURBO
` + TV_K + `
  in vec2 kat; in vec4 renk; out vec2 vUv; flat out ivec2 vKat; out mediump vec3 vIs; out mediump vec3 vTon; out highp vec4 vCam; out highp vec2 vYk; out float vUz; out vec3 vP; uniform highp vec3 uYakin;
  #ifdef BOYA
  in vec3 iBoya;
  #endif
  void main(){ vec4 p=vec4(position,1.); vec3 n=normal;
  #ifdef USE_INSTANCING
    p=instanceMatrix*p; n=mat3(instanceMatrix)*n;
  #endif
    vec4 w=modelMatrix*p; vP=w.xyz; vUv=uv; int tp=int(kat.y+.5),ic=tp>=64?tp-63:0; if(ic>0) tp=5; bool yer=(n.y>.5&&w.y<.7)||tp>=8; vKat=ivec2(int(kat.x+.5),tp+(yer?32:0)+ic*64+(ic>0?(abs(n.x)>.5?1024:0)+(n.x+n.z<0.?2048:0):0)); vUz=renk.r*510.; vTon=tp==8||tp==9?vec3(1.):renk.rgb*renk.rgb;
  #ifdef BOYA
    vTon*=iBoya*iBoya;
  #endif
    vLam=vec4(0.,0.,0.,1.); if(yer) vIs=mix(uYer,uGok,n.y*.5+.5)*(tp==8||tp==9?1.:renk.a); else { koseIsik(w.xyz); if(n.y<=.5) vLam.a=1.; n=normalize(n); float ay=n.y>.5?1.:mix(.60,1.,smoothstep(-.5,11.,w.y)); vIs=kIsik(n,w.xyz,renk.a*ay)*mix(ay,1.,.45); }
    vCam=vec4(0.); vYk=vec2(9.); if(yer){ vec2 pr=w.xz-uGunes.xz/max(uGunes.y,.15)*max(w.y-.2,0.); vCam=vec4((pr-uHarita.xy)*uHarita.z,max(dot(normalize(n),uGunes),0.),0.); vYk=(pr-uYakin.xy)*uYakin.z-.5; } else if(tp>=1&&tp<=5){ vec3 V=normalize(cameraPosition-w.xyz),R=reflect(-V,n); float f=1.-abs(dot(V,n)); f*=f; vCam=vec4(mix(uSis,uZenit,clamp(R.y*1.8+.15,0.,1.))+uGunesR*pow(max(dot(R,uGunes),0.),24.)*.5,(tp==5?.10+.62*f*f:.20+.62*f*f)*(1.-uGece*.7)); }
    gl_Position=projectionMatrix*viewMatrix*w; }
#else
  in vec2 kat; in vec4 renk; out vec2 vUv; flat out vec2 vKat; out vec4 vRenk; out vec3 vN,vP;
  #ifdef BOYA
  in vec3 iBoya;
  #endif
  void main(){ vec4 p=vec4(position,1.); vec3 n=normal;
  #ifdef USE_INSTANCING
    p=instanceMatrix*p; n=mat3(instanceMatrix)*n;
  #endif
  vec4 w=modelMatrix*p; vP=w.xyz; vN=n; vUv=uv; vKat=kat; vRenk=renk;
  #ifdef BOYA
  vRenk.rgb*=iBoya;
  #endif
  gl_Position=projectionMatrix*viewMatrix*w; }
#endif
`,
  fragmentShader: /* glsl */`
#ifdef TURBO
` + TV_P + VITRIN + /* glsl */`
  uniform sampler2DArray uDizi; uniform sampler2D uIsik,uGolge,uGolge2; uniform highp vec4 uFarP[2]; uniform vec3 uFarY[2]; in highp vec2 vYk;
  in highp vec2 vUv; flat in ivec2 vKat; in vec3 vIs; in vec3 vTon; in highp vec4 vCam; in highp float vUz; in highp vec3 vP; out vec4 cik;
  float rast(highp vec2 p){ highp vec2 q=fract(p*vec2(.1031,.1030)); q+=dot(q,q.yx+33.33); return fract((q.x+q.y)*q.x); }
  void main(){
    int tip=vKat.y&31; bool yer=(vKat.y&32)!=0; vec4 t=texture(uDizi,vec3(tip==8||tip==9?vP.xz*.11:vUv,float(vKat.x)),-.55); vec3 alb=t.rgb*t.rgb*vTon; vec3 is=vIs;
    if(yer){
      if(tip==8||tip==9){ highp float a=vUv.x,b=vUv.y; float aa=max(fwidth(a)+fwidth(b),.02); alb*=1.2; if(aa<1.6){ float e=float(min(b,vUz-b)),x=abs(float(a)),k; vec3 kr=vec3(.7);
          if(e>6.5){ if(tip==8){ float o=1.-smoothstep(.06-aa,.06+aa,abs(x-.16)),q=1.-smoothstep(.07-aa,.07+aa,abs(x-3.9)); k=max(o,q*step(.5,float(fract(b/7.)))); kr=o>.02?vec3(.75,.46,.05):kr; } else { k=(1.-smoothstep(.07-aa,.07+aa,x))*step(.45,float(fract(b/6.))); kr=vec3(.75,.55,.18); } }
          else { float yr=tip==8?8.4:5.; k=step(1.6,e)*step(e,4.6)*step(x,yr)*smoothstep(.5-aa,.5+aa,abs(float(fract(a/1.1))-.5)*2.)*.85; float gl=(b<vUz-b)?-float(a):float(a); k=max(k,(1.-smoothstep(.22-aa,.22+aa,abs(e-5.5)))*step(.2,gl)*step(gl,yr)); }
          alb=mix(alb,kr*(.5+t.g),min(k*(.5+t.g*1.6)/(1.+aa),.9)); } }
      highp vec2 m=(vP.xz-uHarita.xy)*uHarita.z; { float u=max(abs(float(vYk.x)),abs(float(vYk.y))),n=smoothstep(.5,.44,u),g=0.; if(n<1.) g=textureLod(uGolge,vCam.xy,0.).r; if(n>0.) g=mix(g,textureLod(uGolge2,vYk+.5,0.).r,n); is+=uGunesR*(float(vCam.z)*(1.-g)); }
      if(uGece>.01){ vec3 lam=texture(uIsik,m).rgb*uGece; is+=lam*2.6; if(uFarP[0].w>0.){ highp vec3 d=vP-uFarP[0].xyz; highp float r2=dot(d,d); if(r2<2500.){ float c=dot(vec3(d*inversesqrt(r2)),uFarY[0]); is+=vec3(1.,.93,.78)*(smoothstep(.80,.97,c)*uFarP[0].w*14./(12.+float(r2)*.09)); } } if(uIslak>.02) is+=lam*uIslak*.8; }
      alb*=1.-.35*uIslak; cik=bitir(alb*is+uSis*(uIslak*.06),vP); return; }
    vec3 c=alb*is; int ic=(vKat.y>>6)&15; float ys=(vKat.y&2048)!=0?-1.:1.;
    if(ic>0){ if(t.a>.30){ highp float s=fract(sin(dot(floor(vP.xz*.125),vec2(12.9898,78.233)))*43758.5453); float ca=smoothstep(.30,.62,t.a); c=mix(c,vitrin(vUv,ic,vP,(vKat.y&1024)!=0?vec2(ys,0.):vec2(0.,ys))*(.62+uGece*(float(s)<.12?-.50:.26)),ca); c=mix(c,vCam.rgb,ca*vCam.a*.8); } }
    else if(tip>=1&&tip<=5){ c=mix(c,vCam.rgb,t.a*vCam.a); if(uGece>.01&&t.a>.3){ highp vec2 h=tip==1?vec2(2.):tip==2?vec2(6.):tip==3?vec2(4.,8.):tip==4?vec2(6.,2.):vec2(1.); float r=rast(floor(vUv*h)+floor(vP.xz*.004)*7.); float yan=step(tip==5?.18:tip==1?.52:.60,r); float r2=fract(r*17.3); vec3 ic=mix(vec3(1.,.62,.28),vec3(.72,.86,1.),step(tip==1?.86:.45,r2))*(.35+r2*.65); vec3 dk=t.rgb*t.rgb; c+=(tip==5?mix(ic,vec3(1.,.80,.52),.55)*(dk*5.+.10):ic*(dk*4.2+.16))*(t.a*yan*uGece); } }
    else if(tip==6) c+=t.rgb*t.rgb*(t.a*(.25+uGece*2.6)); else if(tip==7) c+=alb*(.18+uGece*(vKat.x==26?.75:2.1));
    cik=bitir(c,vP); }
#else
` + ISIK + VITRIN + /* glsl */`
  uniform sampler2DArray uDizi; in highp vec2 vUv; flat in highp vec2 vKat; in highp vec4 vRenk; in highp vec3 vN,vP; out vec4 cik;
  float cizgi(float x,float c,float w,float aa){ return 1.-smoothstep(w-aa,w+aa,abs(x-c)); }
  void main(){
    int tip=int(vKat.y+.5),ic=tip>=64?tip-63:0; if(ic>0) tip=5; highp vec2 uv=vUv; float yol=0.; vec3 n=normalize(vN); vec3 emis=vec3(0.);
    if(tip==8||tip==9) uv=vP.xz*.11;
    vec4 t=texture(uDizi,vec3(uv,vKat.x)); vec3 alb=t.rgb*t.rgb; vec3 tint=vRenk.rgb*vRenk.rgb;
    if(tip==8||tip==9){ // yol çizgileri: hesapla çizilir, ek üçgen yok
      highp float a=vUv.x,b=vUv.y,L=vRenk.r*255.*2.; float aa=clamp(fwidth(a)+fwidth(b),.015,1.2); float e=min(b,L-b); float k=0.; vec3 kr=vec3(.75);
      float orta=step(6.5,e);
      if(tip==8){ float s=max(cizgi(a,-.16,.06,aa),cizgi(a,.16,.06,aa)); k=s*orta; if(s>.01) kr=vec3(.80,.50,.05); float d=step(.5,fract(b/7.)); k=max(k,max(cizgi(a,-3.9,.07,aa),cizgi(a,3.9,.07,aa))*d*orta); k=max(k,max(cizgi(a,-7.7,.07,aa),cizgi(a,7.7,.07,aa))*orta*.8); }
      else { float d=step(.45,fract(b/6.)); k=cizgi(a,0.,.07,aa)*d*orta; if(k>.01) kr=vec3(.8,.62,.2); }
      float yari=tip==8?8.4:5.; float zeb=step(1.6,e)*step(e,4.6)*step(abs(a),yari)*smoothstep(.5-aa*.8,.5+aa*.8,abs(fract(a/1.1)-.5)*2.); k=max(k,zeb*.85);
      float gelen=(b<L-b)?-a:a; // sağdan akış: duran şeridin çizgisi
      k=max(k,cizgi(e,5.5,.22,aa)*step(.2,gelen)*step(gelen,yari));
      k*=1./(1.+aa*1.2); k*=.45+.9*t.g*2.; alb=mix(alb,kr*(.55+t.g),clamp(k,0.,.9)); tint=vec3(1.); yol=1.;
      float iz=exp(-pow(abs(abs(abs(a)-2.)-.8)*1.6,2.)); alb*=1.55*(1.-.2*iz);
    }
    alb*=tint; float ao=tip==8||tip==9?1.:vRenk.a;
    vec3 V=normalize(cameraPosition-vP); vec3 lam;
    vec3 c=isikla(alb,n,vP,V,ao,n.y>.5?1.:0.,lam);
    if(ic>0){ if(t.a>.30){ highp float s=fract(sin(dot(floor(vP.xz*.125),vec2(12.9898,78.233)))*43758.5453); float ca=smoothstep(.30,.62,t.a); c=mix(c,vitrin(vUv,ic,vP,abs(n.x)>.5?vec2(sign(n.x),0.):vec2(0.,sign(n.z)))*(.62+uGece*(float(s)<.12?-.50:.36)),ca); vec3 R=reflect(-V,n); c=mix(c,gokRengi(R)*.9,ca*(.08+.75*pow(1.-max(dot(V,n),0.),3.))); } }
    else if(tip>=1&&tip<=5){
      vec2 h=tip==1?vec2(2.):tip==2?vec2(6.):tip==3?vec2(4.,8.):tip==4?vec2(6.,2.):vec2(1.);
      highp vec2 huc=floor(vUv*h); float r=rast(huc+floor(vP.xz*.004)*7.); float yan=step(tip==5?.18:tip==1?.52:.60,r); float r2=rast(huc*1.7+3.1);
      vec3 ic=mix(vec3(1.,.62,.28),vec3(.72,.86,1.),step(tip==1?.86:.45,r2))*(.35+r2*.65); 
      vec3 R=reflect(-V,n); float f=.10+.75*pow(1.-max(dot(V,n),0.),3.); c=mix(c,gokRengi(R)*.9,t.a*f*(1.-yan*uGece*.7));
      vec3 dk=t.rgb*t.rgb; if(tip==5) emis+=mix(ic,vec3(1.,.80,.52),.55)*(dk*5.5+.10)*(t.a*t.a*yan*uGece*(vKat.x>19.5&&vKat.x<20.5?.55:1.25)); else emis+=ic*(dk*4.2+.16)*(t.a*t.a*yan*uGece);
    } else if(tip==6){ emis+=t.rgb*t.rgb*t.a*(.25+uGece*2.6); }
    else if(tip==7){ emis+=t.rgb*t.rgb*tint*(.18+uGece*(vKat.x>25.5&&vKat.x<26.5?.7:1.7)); }
    if(n.y>.5&&vP.y<.6){ // ıslak zemin yansıması
      float su=0.; if(uIslak>.02) su=uIslak*(yol>.5||tip==0?1.:.4)*smoothstep(.25,.62,texture(uDizi,vec3(vP.xz*.023,4.)).r+uIslak*.18);
      if(su>.01){ float f=.06+.8*pow(1.-max(V.y,0.),4.); c=c*(1.-.45*su)+gokRengi(reflect(-V,vec3(0.,1.,0.)))*f*su; c+=lam*su*(.16+f*1.1); }
    }
    cik=bitir(c+emis,vP);
  }
#endif
`, glslVersion: T.GLSL3 });

// ---- Yaprak / bitki
export const yaprakMlz = new T.ShaderMaterial({ defines: DEF,
  uniforms: uni(), side: T.DoubleSide, glslVersion: T.GLSL3, vertexShader: `
#ifdef USE_INSTANCING
#define SALLA (sin(uZaman*1.1+instanceMatrix[3].x*.31+instanceMatrix[3].z*.17+renk.a*1.5)*.26+sin(uZaman*2.7+position.x*1.3+position.z)*.05*step(.5,renk.a))*renk.a
#else
#define SALLA sin(uZaman*1.3+w.x*.4+w.z*.3)*.06*renk.a
#endif
#ifdef TURBO
` + TV_K + `
  uniform float uZaman; in vec4 renk; out vec2 vUv; out mediump vec3 vIs; out mediump float vKes; out vec3 vP;
  void main(){ vec4 p=vec4(position,1.); vec3 nn=normal;
#ifdef USE_INSTANCING
    p=instanceMatrix*p; nn=mat3(instanceMatrix)*nn;
#endif
    vec4 w=modelMatrix*p; w.xz+=SALLA*vec2(1.,.6); vP=w.xyz; vUv=uv; koseIsik(vP); vLam.a=.35+.65*vLam.a; vec3 V=normalize(cameraPosition-vP); nn=normalize(nn); vIs=(kIsik(nn,vP,.55+.45*nn.y)+uGunesR*(max(dot(-V,uGunes),0.)*.30*vLam.a))*renk.rgb; vKes=mix(.44,.20,clamp(distance(vP,cameraPosition)*.016,0.,1.)); gl_Position=projectionMatrix*viewMatrix*w; }
#else
` + KOSE + /* glsl */`
  uniform float uZaman; in vec4 renk; out vec2 vUv; out vec3 vN,vP; out vec4 vRenk;
  void main(){ vec4 p=vec4(position,1.); vec3 nn=normal;
#ifdef USE_INSTANCING
    p=instanceMatrix*p; nn=mat3(instanceMatrix)*nn;
#endif
    vec4 w=modelMatrix*p; w.xz+=SALLA*vec2(1.,.6); vP=w.xyz; vN=nn; vUv=uv; vRenk=renk; koseIsik(vP); gl_Position=projectionMatrix*viewMatrix*w; }
#endif
`,
  fragmentShader: `
#ifdef TURBO
` + TV_P + `
  uniform sampler2D uYaprak; in highp vec2 vUv; in vec3 vIs; in float vKes; in highp vec3 vP; out vec4 cik; void main(){ vec4 t=texture(uYaprak,vUv); if(t.a<vKes) discard; cik=bitir(t.rgb*t.rgb*vIs,vP); }
#else
` + ISIK + /* glsl */`
  uniform sampler2D uYaprak; in highp vec2 vUv; in highp vec3 vN,vP; in highp vec4 vRenk; out vec4 cik;
#ifdef HAFIF
  in vec4 vLam;
#endif
  void main(){ vec4 t=texture(uYaprak,vUv); if(t.a<mix(.44,.20,clamp(distance(vP,cameraPosition)*.010,0.,1.))) discard; vec3 lam; vec3 V=normalize(cameraPosition-vP); vec3 n=normalize(vN);
    vec3 alb=t.rgb*t.rgb*vRenk.rgb;
#ifdef HAFIF
    vec3 c=isikGolge(alb,n,vP,.55+.45*n.y,.35+.65*vLam.a,vLam.rgb);
#else
    vec3 c=isikla(alb,n,vP,V,.55+.45*n.y,.0,lam);
#endif
    c+=alb*uGunesR*max(dot(-V,uGunes),0.)*.35; cik=bitir(c,vP); }
#endif
` });

// ---- Araç gövdesi (InstancedMesh): iRenk.rgb boya, iRenk.w hasar
const instKafa = `
#ifdef TURBO
` + TV_K + `
  in vec4 iRenk; out vec2 vUv; out mediump vec3 vIs,vYan; out mediump vec4 vRenk; out vec3 vP; uniform mediump float uParlak;
#else
` + KOSE + /* glsl */`in vec4 iRenk; out vec2 vUv; out vec3 vN,vP,vL; out vec4 vRenk;
#endif
  vec3 ezik(vec3 p,float h){ if(h<.12) return p; vec3 q=floor(p*vec3(2.6,3.,2.2)+.5); float r=fract(sin(dot(q,vec3(12.9,78.2,37.7)))*4375.5), k=smoothstep(.12,1.,h)*smoothstep(.25,.6,p.y); float uc=smoothstep(.45,1.,abs(p.z)/2.3); vec3 d=vec3(-sign(p.x)*r*.16,-r*.10,-sign(p.z)*(r*.30+.06)*uc); d+=.05*sin(p.zxy*vec3(7.,9.,8.)); return p+d*k; }
#ifdef TURBO
  void main(){ vec4 w=modelMatrix*(instanceMatrix*vec4(ezik(position,iRenk.w),1.)); vP=w.xyz; vec3 n=normalize(mat3(instanceMatrix)*normal); vUv=uv; vRenk=iRenk; vRenk.rgb*=1.25; vRenk.w=smoothstep(.55,.80,position.y); koseIsik(vP); float h=iRenk.w,kr=1.-.45*h; if(h>.96) kr=.05; vIs=kIsik(n,vP,.55+.45*smoothstep(-.6,.6,n.y+position.y*.6))*kr; vec3 V=normalize(cameraPosition-vP),R=reflect(-V,n); float f=(.10+.75*pow(1.-max(dot(V,n),0.),4.))*uParlak*(1.-h*.8); float g=max(dot(R,uGunes),0.); g*=g; g*=g; g*=g; g*=g; g*=g; vYan=((R.y>0.?mix(uSis,uZenit,min(R.y*(2.4-1.5*R.y),1.)):mix(uSis,uYer*.35,min(-R.y*5.,1.)))+vLam.rgb*.6)*f+uGunesR*g*.6*uParlak*(1.-h); gl_Position=projectionMatrix*viewMatrix*w; }
#else
  void main(){ vec4 w=modelMatrix*(instanceMatrix*vec4(ezik(position,iRenk.w),1.)); vL=position; vP=w.xyz; vN=mat3(instanceMatrix)*normal; vUv=uv; vRenk=iRenk; koseIsik(vP); gl_Position=projectionMatrix*viewMatrix*w; }
#endif
`;
// Ayrıntılı araç boyası: pişmiş renk + gölge, piksel başına yüzey yönü ve yolda akan şehir yansıması. Bütün kalite ayarlarında aynı
// ışıklı yazılar ve yön levhaları
export function yaziMlz(tex) { return new T.ShaderMaterial({ defines: DEF, uniforms: uni({ uTex: { value: tex } }), glslVersion: T.GLSL3, side: T.DoubleSide, vertexShader: 'in float isi; out vec2 vUv; out float vI; out vec3 vP; void main(){ vUv=uv; vI=isi; vP=position; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: `
#ifdef TURBO
` + TV_P + `
#else
` + ISIK + `
#endif
  uniform sampler2D uTex; in highp vec2 vUv; in float vI; in highp vec3 vP; out vec4 cik; void main(){ vec4 t=texture(uTex,vUv); if(t.a<.35) discard; vec3 b=t.rgb*t.rgb; cik=bitir(b*(mix(uYer,uGok,.6)+uGunesR*.22+vI*(.35+uGece*1.5)+uGece*.25),vP); }` }); }
export const YANS = { value: null };
export function yansKur() { // yansıma dokusu: R bina kütlesi, G pencere/lamba ışıkları (döşenir)
  const N = 128, d = new Uint8Array(N * N * 4), r = tohum(77); const R = new Float32Array(N * N), G = new Float32Array(N * N); for (let k = 0; k < 26; k++) { const x = r() * N | 0, y = r() * N | 0, w = 10 + r() * 26 | 0, h = 10 + r() * 26 | 0, v = .55 + r() * .45; for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) R[((y + j) % N) * N + (x + i) % N] = v; } for (let k = 0; k < 260; k++) { const x = r() * N | 0, y = r() * N | 0, v = .35 + r() * .65, w = 1 + r() * 3 | 0; for (let j = 0; j < 2; j++) for (let i = 0; i < w; i++) G[((y + j) % N) * N + (x + i) % N] = v * 3.4; }
  const yay = (A, n) => { for (let p = 0; p < n; p++) for (const [dx, dy] of [[1, 0], [0, 1]]) { const B = A.slice(); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const g = k => B[((y + dy * k + N) % N) * N + (x + dx * k + N) % N]; A[y * N + x] = (g(-2) + g(-1) * 2 + g(0) * 3 + g(1) * 2 + g(2)) / 9; } } }; yay(R, 9); yay(G, 4);
  for (let i = 0; i < N * N; i++) { d[i * 4] = R[i] * 255; d[i * 4 + 1] = Math.min(255, G[i] * 255); d[i * 4 + 3] = 255; } const t = new T.DataTexture(d, N, N, T.RGBAFormat); t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.needsUpdate = true; YANS.value = t; }
const EZIK = /* glsl */`vec3 ezik(vec3 p,float h){ if(h<.12) return p; vec3 q=floor(p*vec3(2.6,3.,2.2)+.5); float r=fract(sin(dot(q,vec3(12.9,78.2,37.7)))*4375.5), k=smoothstep(.12,1.,h)*smoothstep(.25,.6,p.y); float uc=smoothstep(.45,1.,abs(p.z)/2.3); vec3 d=vec3(-sign(p.x)*r*.16,-r*.10,-sign(p.z)*(r*.30+.06)*uc); d+=.05*sin(p.zxy*vec3(7.,9.,8.)); return p+d*k; }`;
export function arabaMlz(renk, yon, ek = {}) {
  return new T.ShaderMaterial({ defines: Object.assign(ek.teker ? { TEKER: 1 } : ek.kapi ? (ek.kapi === 1 ? { KAPI: 1, KABIN: 1 } : { KAPI: ek.kapi }) : ek.kab ? { KABIN: 1 } : {}, DEF), uniforms: uni({ uTex: { value: renk }, uYon: { value: yon }, uYans: YANS, uKp: { value: ek.kp || null }, uKg: { value: ek.kg || null }, uKh: { value: ek.kh || null }, uKi: { value: ek.ki || null }, uKo: { value: ek.ko || null }, uKr: { value: ek.kr || null } }), glslVersion: T.GLSL3, side: ek.cift ? T.DoubleSide : T.FrontSide, vertexShader: /* glsl */`
#ifdef HAFIF
#define QP mediump
#else
#define QP highp
#endif
  uniform QP vec3 uGunes; uniform highp vec3 uHarita; uniform sampler2D uIsik,uGolge; uniform QP float uGece; uniform highp vec4 uFarP[2]; uniform QP vec3 uFarY[2]; uniform highp vec4 uFlasP[2]; uniform QP vec3 uFlasR[2];
  in vec4 iRenk; out vec2 vUv; out QP vec4 vEk; out vec3 vP; flat out vec3 vX,vY; flat out QP vec4 vRenk; ` + EZIK + /* glsl */`
#ifdef TEKER
  in vec4 aT; out QP vec4 vT; out QP vec3 vNn;
#endif
#ifdef KAPI
  in vec3 iKap; flat out vec3 vKp;
#endif
#ifdef KABIN
  out highp vec3 vLk,vCk; flat out float vDolu;
#elif defined(KAPI)
  out highp vec3 vLk;
#endif
  void main(){ mat3 M=mat3(instanceMatrix); vec4 w=modelMatrix*(instanceMatrix*vec4(ezik(position,mod(iRenk.w,2.)),1.)); vP=w.xyz; vUv=uv; vX=normalize(M[0]); vY=normalize(M[1]); vRenk=vec4(iRenk.rgb,mod(iRenk.w,2.)); vec3 n=normalize(M*normal);
#ifdef KAPI
    vKp=iKap;
#endif
#ifdef KABIN
    vLk=position; vCk=(cameraPosition-vP)*M; vDolu=floor(iRenk.w*.5);
#elif defined(KAPI)
    vLk=position;
#endif
#ifdef TEKER
    vP=(modelMatrix*(instanceMatrix*vec4(position,1.))).xyz; w=vec4(vP,1.); vT=aT; vNn=normalize(vX*normal.x+cross(vX,vY)*normal.z+vY*normal.y);
#endif

    vec2 m=(vP.xz-uHarita.xy)*uHarita.z; float h=max(vP.y-.2,0.); vEk=vec4(0.); if(uGece>.01) vEk.rgb=textureLod(uIsik,m,0.).rgb*(uGece*exp(-max(vP.y-3.5,0.)*.16)*2.4*(.62+.38*n.y)); vEk.a=1.-textureLod(uGolge,m-uGunes.xz/max(uGunes.y,.15)*h*uHarita.z,0.).r*.88;
    for(int i=0;i<2;i++){ if(uFarP[i].w>0.){ vec3 d=vP-uFarP[i].xyz; float r=length(d); d/=r; vEk.rgb+=vec3(1.,.93,.78)*(smoothstep(.80,.97,dot(d,uFarY[i]))*uFarP[i].w*max(dot(n,-d)*.7+.3,0.)*34./(12.+r*r*.09)); } if(uFlasP[i].w>0.){ vec3 d=uFlasP[i].xyz-vP; float r2=dot(d,d); vEk.rgb+=uFlasR[i]*(uFlasP[i].w*max(dot(n,normalize(d))*.6+.4,0.)/(1.+r2*.06)); } }
    gl_Position=projectionMatrix*viewMatrix*w; }`, fragmentShader: `
#ifdef TURBO
` + TV_P + `
#else
` + ISIK + /* glsl */`
#endif
  uniform sampler2D uTex,uYon,uYans,uGokD; uniform vec3 uBulL; in highp vec2 vUv; in vec4 vEk; in highp vec3 vP; flat in highp vec3 vX,vY; flat in vec4 vRenk; out vec4 cik;
#ifdef TEKER
  in vec4 vT; in vec3 vNn;
#endif
#ifdef KAPI
  flat in highp vec3 vKp; uniform highp vec3 uKp[8]; uniform highp vec4 uKh; uniform highp vec3 uKi;
#if KAPI!=1
  in highp vec3 vLk;
#endif
#endif
#ifdef KABIN
  in highp vec3 vLk,vCk; flat in float vDolu; uniform highp vec3 uKg; uniform highp vec4 uKo; uniform vec3 uKr;
  // camın arkası: ışın kabin kutusuna girer; koltuklar, şoför ve karşı camdan görünen dışarısı
  vec3 kabin(highp vec3 o,highp vec3 d,vec3 amb,vec3 X,vec3 Y,vec3 Z){ highp vec3 lo=vec3(-uKg.z+.08,uKg.y-.75,uKo.z-1.55),hi=vec3(uKg.z-.08,uKo.w+.01,uKg.x+.34),iv=1./(d+vec3(1e-5)),t3=max((lo-o)*iv,(hi-o)*iv); highp float t=min(t3.x,min(t3.y,t3.z)),en=t; vec3 p=o+d*t; vec3 w=X*d.x+Y*d.y+Z*d.z;
    vec3 dis=mix(uYer*.34,mix(uSis,uZenit,max(w.y,0.)),smoothstep(-.05,.09,w.y))*.72,c=mix(uKr*amb*(d.y>0.?1.1:.5),dis,(t<t3.y?1.:0.)*smoothstep(uKg.y-.01,uKg.y+.03,p.y));
#define EL(C,R,K) { highp vec3 r=1./(R),oo=(o-(C))*r,dd=d*r; highp float a=dot(dd,dd),b=dot(oo,dd),q=b*b-a*(dot(oo,oo)-1.); if(q>0.){ highp float s=(-b-sqrt(q))/a; if(s>0.&&s<en){ en=s; vec3 n=normalize((oo+dd*s)*r); c=(K)*amb*(.62+.38*n.y+.22*abs(n.x)); } } }
#define KT(C,R,K) { highp vec3 oo=(o-(C))*iv,rr=abs(iv)*(R),a=-oo-rr,b=-oo+rr; highp float s=max(max(a.x,a.y),a.z),e=min(min(b.x,b.y),b.z); if(s<e&&s>0.&&s<en){ en=s; c=(K)*amb*(s==a.y?1.15:s==a.x?.95:.72); } }
    float H=uKo.y; for(float s=1.;s>-1.5;s-=2.){ highp float x=uKo.x*s; EL(vec3(x,uKg.y-.24,uKo.z-.25),vec3(.27,.46,.115),uKr*.34) EL(vec3(x,min(H-.03,uKg.y+.215),uKo.z-.30),vec3(.145,.095,.06),uKr*.30) /* koltuk: yuvarlak sırt ve başlık, koyu döşeme */
      if(vDolu>(s>0.?.5:1.5)){ float h=fract(dot(vRenk.rgb,vec3(17.3,41.7,73.1))*3.7+s*.37); vec3 ten=mix(vec3(.62,.40,.28),vec3(.30,.17,.11),step(.7,h)),giy=.5+.5*cos(6.28*(h*vec3(1.,1.3,1.7)+vec3(0.,.33,.67))); giy=mix(vec3(dot(giy,vec3(.33))),giy,.42)*(.35+fract(h*7.7)*.75);
        EL(vec3(x,H-.43,uKo.z-.05),vec3(.225,.27,.13),giy*giy*.60+.02) EL(vec3(x,H-.135,uKo.z-.01),vec3(.055,.09,.055),ten) EL(vec3(x,H,uKo.z+.015),vec3(.077,.115,.092),ten) EL(vec3(x,H+.030,uKo.z-.022),vec3(.088,.108,.098),vec3(.05,.035,.025)) } } return c; }
#endif
  // bulutların boyadaki yansıması: gökyüzü dokusundan, atan ve asin yaklaşık
  vec3 bulutY(vec3 R,vec3 g){ highp float x=abs(R.x),z=abs(R.z),m=min(x,z)/(max(x,z)+1e-4),u=m*(.9724-.1919*m*m); u=x>z?u:1.5708-u; u=R.x<0.?3.14159-u:u; u=R.z<0.?-u:u; float e=max(R.y,0.); e*=.64+.36*e*e*e; vec4 b=textureLod(uGokD,vec2(u*.159155,1.-mix(sqrt(e),e,.3)),1.5); float L=dot(b.rgb,uBulL);
    return mix(g,uGunesR*(.34*L*(.75+.35*L))+uZenit*.30+uSis*.24,b.a*(1.-uIslak*.6)*smoothstep(.01,.10,R.y)); }
  void main(){
#ifdef KAPI
    highp float ks=1.; for(int i=0;i<8;i++) ks=min(ks,dot(uKp[i].xy,vLk.zy)+uKp[i].z); bool kic=ks>0.&&abs(vLk.x)>.42&&(vLk.x>0.?vKp.x>.5:vKp.y>.5); highp float kt=(vLk.z-uKh.x)/(uKh.y-uKh.x); bool kpt=kt>0.&&kt<1.&&abs(vLk.x)<mix(uKh.z,uKh.w,kt)-.05*pow(max(kt*5.-4.,0.),2.)&&vLk.y>mix(uKi.x,uKi.y,kt)-.13;
#if KAPI==3
    if(!kpt) discard;
#else
    if(kic==(KAPI==1)) discard;
#if KAPI==1
    if(kpt&&mod(vKp.z,2.)>.5) discard;
#endif
#endif
    
#if KAPI==1
    if(vKp.x>1.5&&abs(vLk.x)<uKg.z+.03&&(vLk.z<uKg.x+.06||vLk.z<uKg.x+.80&&vLk.y>uKg.y+.05)) discard; // şoför gözü: kabin parçaları görüşü kapatmasın
#endif
#endif
#ifdef TEKER
    vec4 q=vec4(0.,0.,0.,abs(vT.a)),t=vec4(vT.a<0.?vT.rgb*sqrt(vRenk.rgb):vT.rgb,0.); vec3 n=normalize(vNn);
#else
    vec4 t=texture(uTex,vUv),q=texture(uYon,vUv); vec3 nl=q.xyz*2.-1.; highp vec3 vZ=cross(vX,vY); vec3 n=normalize(vec3(vX*nl.x+vY*nl.y+vZ*nl.z));
#endif
#ifdef KAPI
#if KAPI==1
    { float on=step(1.5,mod(vKp.z,4.)),ar=step(3.5,vKp.z); if((vLk.z>uKi.z-.34&&on>.5||vLk.z<-uKi.z+.34&&ar>.5)&&vLk.y<.60+.10*sin(vLk.x*9.)&&vLk.y>.20&&q.a<.93){ float iz=step(.5,fract(vLk.y*7.)); t=vec4(vec3(.16+.10*iz),0.); q.a=.15; } }
#endif
    if(!gl_FrontFacing){ n=-n; if(t.a>.4) t=vec4(.46,.46,.47,0.); q.a=.2; }
#endif
    float has=vRenk.w,boya=min(1.,t.a*2.8),gl=q.a*(1.-has*.85); vec3 b=t.rgb*t.rgb; b*=1.-t.a*(1.-boya)*2.; vec3 alb=mix(b,b*vRenk.rgb*.62,boya)*(1.-has*.45); /* panel aralarında beyaz nokta kalmasın */ alb*=1.-smoothstep(.955,.99,has)*.94;
    vec3 V=normalize(vec3(cameraPosition-vP)); float nv=max(dot(n,V),0.); vec3 R=reflect(-V,n); float ust=max(R.y,0.),a=1.-ust; a*=a; vec3 gok=bulutY(R,mix(uZenit,uSis,a*a));
    highp vec2 y=(vP.xz+R.xz*(7./(ust+.2)))*.0095; vec2 c=texture(uYans,y).rg; float bm=smoothstep(.75,.15,ust)*c.r*.85; vec3 cev=mix(gok,gok*.22+uYer*.34,bm)+vec3(1.,.74,.45)*(c.g*smoothstep(.85,.25,ust)*uGece*1.25); cev=mix(uYer*.34+vEk.rgb*.10,cev,smoothstep(-.02,.12,R.y));
    float pr=smoothstep(.42,.60,gl),lam=smoothstep(.90,.97,q.a),lu=dot(b,vec3(.33)); float met=(1.-boya)*smoothstep(.03,.30,lu)*(1.-lam),f0=mix(.075,.50,met); alb*=1.-met*.62; /* krom ve jant: rengi yansımadan gelir */ float fr=1.-nv; float f2=fr*fr; fr=f2*f2*fr; float f=(f0+(1.-f0)*.62*fr)*pr;
    float gs=max(dot(R,uGunes),0.),g2=gs*gs; g2*=g2; float g3=g2*g2; g3*=g3; g3*=g3; float g4=g3*g3; g4*=g4; g4*=g4; /* güneş parıltısı: dar ve keskin çekirdek, çevresinde boyanın rengini alan hafif hale */ vec3 is=mix(uYer,uGok,n.y*.5+.5)*1.05+uGunesR*(max(dot(n,uGunes),0.)*vEk.a)+vEk.rgb;
#ifdef KABIN
    float cam=step(t.a,.08)*step(.6,q.a)*step(max(t.r,max(t.g,t.b)),.25)*step(uKg.y-.07,vLk.y); if(cam>.5&&has<.97){ vec3 V2=cameraPosition-vP; float kirik=smoothstep(.42,.62,has); vec3 amb=uGok*.50+uYer*.22+uGunesR*(vEk.a*.16)+vEk.rgb*.35,ic=dot(V2,V2)<3000.?kabin(vLk-vCk*.0,-normalize(vCk),amb,vX,vY,vZ):uKr*amb*.5; float cat=0.;
      if(kirik>0.){ highp vec2 u=vec2(vLk.z+vLk.x*.9,vLk.y*1.2)*2.6,hu=floor(u),fu=fract(u)-.5; float hh=fract(sin(dot(hu,vec2(12.98,78.2)))*43758.5); fu+=vec2(hh-.5,fract(hh*7.3)-.5)*.5; float an=atan(fu.y,fu.x),rr=length(fu); cat=(smoothstep(.030,.004,abs(fract(an*2.07+sin(rr*17.+hh*9.)*.12)-.5)*rr*1.6)+.7*smoothstep(.016,.002,abs(fract(rr*3.6+sin(an*5.)*.14)-.5)*.30))*step(rr,.62)*kirik; }
      vec3 g=ic*vec3(.70,.80,.78)*(1.-f)+cev*f*(1.-kirik*.5)+uGunesR*(vEk.a*(1.-has)*(g4*2.4+g3*.07)); g=mix(g,vec3(.85,.92,.92)*(uGok*.6+uGunesR*vEk.a*.35),min(cat,1.)*.75); cik=bitir(g,vP); return; }
#endif
    alb*=mix(1.,.66+.52*nv,boya); /* boyanın derinliği: kenara doğru koyulaşır */ vec3 k=alb*is*(1.-f*.7)+cev*f+uGunesR*(vEk.a*(1.-has))*pr*(g4*2.6+g3*mix(vec3(.10),alb*.9+.05,boya)+alb*g2*.16*boya)+vEk.rgb*pr*.05; k+=b*lam*uGece*(1.-has)*1.4; cik=bitir(k,vP); }` });
}
export function aracMlz(tex, ek = {}) {
  return new T.ShaderMaterial({ defines: DEF, uniforms: uni({ uTex: { value: tex }, uParlak: { value: ek.parlak ?? 1 } }), glslVersion: T.GLSL3, side: ek.cift ? T.DoubleSide : T.FrontSide, vertexShader: instKafa, fragmentShader: `
#ifdef TURBO
` + TV_P + `
  uniform sampler2D uTex; in highp vec2 vUv; in vec3 vIs,vYan; in vec4 vRenk; in highp vec3 vP; out vec4 cik; void main(){ vec4 t=texture(uTex,vUv); vec3 b=t.rgb*t.rgb; float y=max(t.a,b.g<.05?.9*vRenk.w:.2); if(vUv.x>.9998){ t.a=0.; bool l=vUv.y>.5; b=vec3(l?.018:.24); y=l?.02:.35; } cik=bitir(mix(b,b*vRenk.rgb,t.a)*vIs+vYan*y,vP); }
#else
` + ISIK + /* glsl */`
  uniform sampler2D uTex; uniform float uParlak; in highp vec2 vUv; in highp vec3 vN,vP,vL; in highp vec4 vRenk; out vec4 cik;
#ifdef HAFIF
  in vec4 vLam;
#endif
  void main(){ vec4 t=texture(uTex,vUv); if(vUv.x>.9998) t=vec4(vec3(vUv.y>.5?.14:.5),0.); vec3 n=normalize(vN); vec3 V=normalize(cameraPosition-vP); vec3 lam;
    float has=vRenk.w; vec3 b=t.rgb*t.rgb; float parla=t.a; vec3 alb=mix(b,b*vRenk.rgb*1.25,t.a);
    highp vec3 kp=vL*vec3(5.3,8.1,4.7); float kn=sin(kp.x+2.*sin(kp.z*.7))*sin(kp.y+1.7*sin(kp.x*.6))+.6*sin(kp.z*2.3+kp.y*1.9); float kir=smoothstep(.15,1.1,kn+has*.9-.35)*clamp(has*1.3-.15,0.,1.); alb=mix(alb,vec3(.055,.05,.045),.72*kir); parla*=1.-kir; alb=mix(alb,vec3(.012),smoothstep(.96,1.,has));
    float ao=.55+.45*smoothstep(-.6,.6,n.y+vL.y*.6);
#ifdef HAFIF
    lam=vLam.rgb; vec3 c=isikGolge(alb,n,vP,ao,vLam.a,lam);
#else
    vec3 c=isikla(alb,n,vP,V,ao,.85,lam);
#endif

    vec3 R=reflect(-V,n); float ndv=max(dot(V,n),0.); float cam=(1.-t.a)*(1.-smoothstep(.03,.12,dot(b,vec3(.333))))*step(.55,vL.y);
    float f=(mix(.05,.10,max(parla,cam))+.75*pow(1.-ndv,4.))*uParlak*(1.-has*.75);
    vec3 yans=R.y>0.?gokRengi(R):mix(uSis,uYer*.35,min(-R.y*5.,1.)); yans+=lam*.8*smoothstep(.2,.9,R.y);
    c=mix(c,yans,f*max(parla,cam)*.85+f*.12); { float sp=max(dot(R,uGunes),0.); sp*=sp; sp*=sp; sp*=sp; sp*=sp; sp*=sp; c+=uGunesR*sp*sp*.7*max(parla,cam)*(1.-has); }
    cik=bitir(c,vP); }
#endif
` });
}

// ---- Yere düşen gerçek gölge: araç ya da insan güneş yönünde yere yatırılır; şablon tamponu üst üste binen yerlerin iki kez kararmasını önler
export const G_KOYU = { value: .6 };
export function yereGolge(palet) { return new T.ShaderMaterial({ uniforms: uni({ uPal: { value: palet || null }, uKoyu: G_KOYU }), glslVersion: T.GLSL3, side: T.DoubleSide, transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, stencilWrite: true, stencilFunc: T.EqualStencilFunc, stencilRef: 0, stencilZPass: T.IncrementStencilOp, stencilFail: T.KeepStencilOp, stencilZFail: T.KeepStencilOp, vertexShader: `uniform vec3 uGunes; in vec4 iRenk; out vec3 vP; ` + (palet ? `uniform highp sampler2D uPal; in vec2 kemik; in float agir; in vec4 iKare;
  mat4 K(float b,float f){ int x=int(b+.5)*3,y=int(f+.5); vec4 a=texelFetch(uPal,ivec2(x,y),0),c=texelFetch(uPal,ivec2(x+1,y),0),d=texelFetch(uPal,ivec2(x+2,y),0); return transpose(mat4(a,c,d,vec4(0.,0.,0.,1.))); }` : '') + `
  void main(){ ${palet ? 'vec4 w=instanceMatrix*(K(kemik.x,iKare.x)*vec4(position,1.)); float gy=instanceMatrix[3].y;' : 'vec4 w=instanceMatrix*vec4(position,1.); float gy=iRenk.x;'} float h=max(w.y-gy,0.); w.xz-=uGunes.xz/max(uGunes.y,.24)*h; w.y=gy+.03; vP=w.xyz; mat4 M=projectionMatrix*viewMatrix; gl_Position=M*w; w.y+=.17; vec4 q=M*w; gl_Position.z=q.z/q.w*gl_Position.w; }`, fragmentShader: `precision highp float; uniform float uKoyu; uniform vec3 uGunes,uHarita,uYakin; uniform sampler2D uGolge,uGolge2; in vec3 vP; out vec4 c;
  void main(){ vec2 p=vP.xz-uGunes.xz/max(uGunes.y,.15)*max(vP.y-.2,0.),y=(p-uYakin.xy)*uYakin.z,k=abs(y-.5); float g=max(k.x,k.y)<.47?textureLod(uGolge2,y,0.).r:textureLod(uGolge,(p-uHarita.xy)*uHarita.z,0.).r; c=vec4(.008,.012,.025,uKoyu*(1.-g)); }` }); }

// ---- İnsanlar: kemik paleti dokusundan, örnekli çizim (işlemci yükü sıfıra yakın)
export function insanMlz(tex, palet, uzak) { // uzak: köşe verisi dokudan okunur, bütün uzak insanlar tek çizimde
  return new T.ShaderMaterial({ defines: uzak ? Object.assign({ UZAK: 1 }, DEF) : DEF, uniforms: uni({ uTex: { value: tex }, uPal: { value: palet }, uVer: { value: uzak || null } }), glslVersion: T.GLSL3, side: T.DoubleSide, vertexShader: `
#ifdef TURBO
` + TV_K + `
  out mediump vec3 vIs,vTon; out vec3 vP; out vec2 vUv;
#else
` + KOSE + `
  out vec2 vUv; out vec3 vN,vP; out vec4 vRenk;
#endif
` + /* glsl */`
  uniform highp sampler2D uPal; in vec4 iKare; in vec4 iRenk;
#ifdef UZAK
  uniform highp sampler2D uVer; in float iTip; flat out float vTip;
#else
  in vec2 kemik; in float agir;
#endif
  mat4 K(float b,float f){ int x=int(b+.5)*3,y=int(f+.5); vec4 a=texelFetch(uPal,ivec2(x,y),0),c=texelFetch(uPal,ivec2(x+1,y),0),d=texelFetch(uPal,ivec2(x+2,y),0); return transpose(mat4(a,c,d,vec4(0.,0.,0.,1.))); }
  void main(){
#ifdef UZAK
    int tx=gl_VertexID*3,ty=int(iTip+.5); vec4 e0=texelFetch(uVer,ivec2(tx,ty),0),e1=texelFetch(uVer,ivec2(tx+1,ty),0),e2=texelFetch(uVer,ivec2(tx+2,ty),0); vec3 PO=e0.xyz,NO=e1.xyz; vec2 UV0=vec2(e0.w,e1.w),KE=e2.xy; float AG=e2.z; vTip=iTip;
    mat4 A=K(KE.x,iKare.x)*AG+K(KE.y,iKare.x)*(1.-AG);
#else
    vec3 PO=position,NO=normal; vec2 UV0=uv; mat4 A=K(kemik.x,iKare.x)*agir+K(kemik.y,iKare.x)*(1.-agir); if(iKare.z>.01) A=A*(1.-iKare.z)+(K(kemik.x,iKare.y)*agir+K(kemik.y,iKare.y)*(1.-agir))*iKare.z;
#endif
    mat4 M=instanceMatrix*A; vec4 w=M*vec4(PO,1.); vP=w.xyz; vUv=UV0;
#ifdef TURBO
    NO=mix(NO,normalize(PO-vec3(0.,1.60,.0)),step(1.50,PO.y)*smoothstep(.07,.0,PO.z)*.85); /* saç: katmanlar aynı ışığı alsın */ vec3 n=normalize(mat3(M)*NO); koseIsik(vP); vec3 V=normalize(cameraPosition-vP); float kn=1.-abs(dot(n,V)); vIs=(kIsik(n,vP,.8)+(uGok*.5+vLam.rgb)*kn*kn*kn*1.2)*1.15+vec3(.5,.07,.05)*iRenk.w; float ek=min(iRenk.r,min(iRenk.g,iRenk.b)); ek=ek>1.15?ek:1.; /* film ışığı: yüze de vurur */ vTon=PO.y>1.50?vec3(ek):iRenk.rgb;
#else
    NO=mix(NO,normalize(PO-vec3(0.,1.60,.0)),step(1.50,PO.y)*smoothstep(.07,.0,PO.z)*.85); vN=mat3(M)*NO; vRenk=vec4(PO.y>1.50?vec3(1.):iRenk.rgb,iRenk.w); koseIsik(vP);
#endif
    gl_Position=projectionMatrix*viewMatrix*w; }`,
  fragmentShader: `
#ifdef TURBO
` + TV_P + `

#ifdef UZAK
  uniform mediump sampler2DArray uTex; flat in float vTip;
#define DOK texture(uTex,vec3(vUv,vTip))
#else
  uniform sampler2D uTex;
#define DOK texture(uTex,vUv)
#endif
  in highp vec2 vUv; in vec3 vIs,vTon; in highp vec3 vP; out vec4 cik; void main(){ vec4 t=DOK; if(t.a<.45) discard; float ten=smoothstep(.08,.20,t.r-t.b)*smoothstep(.02,.07,t.r-t.g)*smoothstep(.30,.42,t.r); cik=bitir(t.rgb*t.rgb*vIs*mix(vTon,vec3(min(vTon.r,min(vTon.g,vTon.b))>1.15?vTon.g:1.),ten),vP); }
#else
` + ISIK + /* glsl */`
#ifdef UZAK
  uniform mediump sampler2DArray uTex; flat in float vTip;
#define DOK texture(uTex,vec3(vUv,vTip))
#else
  uniform sampler2D uTex;
#define DOK texture(uTex,vUv)
#endif
  in highp vec2 vUv; in highp vec3 vN,vP; in highp vec4 vRenk; out vec4 cik;
#ifdef HAFIF
  in vec4 vLam;
#endif
  void main(){ vec4 t=DOK; if(t.a<.45) discard; vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec3 V=normalize(cameraPosition-vP); vec3 lam;
    float ten=smoothstep(.08,.20,t.r-t.b)*smoothstep(.02,.07,t.r-t.g)*smoothstep(.30,.42,t.r); vec3 alb=t.rgb*t.rgb*mix(vRenk.rgb,vec3(1.),ten)*1.15; 
#ifdef HAFIF
    lam=vLam.rgb; vec3 c=isikGolge(alb,n,vP,.8,vLam.a,lam);
#else
    vec3 c=isikla(alb,n,vP,V,.8,.85,lam);
#endif
    c+=alb*(uGok*.5+lam)*pow(max(1.-max(dot(n,V),0.),.001),3.)*1.2; c+=vec3(1.,.15,.1)*vRenk.w*.5; cik=bitir(c,vP); }
#endif
` });
}

// ---- Işık huzmesi / parçacık / işaretçi (toplamalı, tek çizim)
export class Pul { // kameraya dönük kareler
  constructor(n, toplam) {
    this.n = n; const g = this.geo = new T.InstancedBufferGeometry();
    g.setAttribute('position', new T.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    this.p = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(T.DynamicDrawUsage); this.r = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(T.DynamicDrawUsage); this.t = new T.InstancedBufferAttribute(new Float32Array(n * 2), 2).setUsage(T.DynamicDrawUsage);
    g.setAttribute('iP', this.p); g.setAttribute('iR', this.r); g.setAttribute('iT', this.t); g.instanceCount = 0;
    const m = new T.ShaderMaterial({ defines: DEF, uniforms: uni(), glslVersion: T.GLSL3, transparent: true, depthWrite: false, blending: toplam ? T.CustomBlending : T.NormalBlending, blendSrc: T.OneFactor, blendDst: T.OneFactor,
      vertexShader: `
#ifdef HAFIF
  uniform mediump vec3 uGunes;
#else
  uniform highp vec3 uGunes;
#endif
  in vec4 iP,iR; in vec2 iT; out vec2 vK; out vec4 vR; out vec3 vP; flat out float vT; flat out vec2 vG;
      void main(){ vec4 v=viewMatrix*vec4(iP.xyz,1.); float c=cos(iT.y),s=sin(iT.y); vec2 q=position.xy; vK=q; vec2 g=(viewMatrix*vec4(uGunes,0.)).xy; vG=vec2(g.x*c+g.y*s,-g.x*s+g.y*c); q=vec2(q.x*c-q.y*s,q.x*s+q.y*c); v.xy+=q*iP.w; v.z+=iT.x>1.5?0.:.25; vR=iR; if(iT.x>1.5) vR.w*=smoothstep(.7,3.2,-v.z); vP=iP.xyz; vT=iT.x; gl_Position=projectionMatrix*v; }`,
      fragmentShader: ISIK + `in highp vec2 vK; in highp vec4 vR; in highp vec3 vP; flat in highp float vT; flat in highp vec2 vG; out vec4 cik; highp float hs(highp vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); } highp float gr(highp vec2 p){ highp vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(hs(i),hs(i+vec2(1.,0.)),f.x),mix(hs(i+vec2(0.,1.)),hs(i+vec2(1.)),f.x),f.y); }
      void main(){ float d=length(vK); if(d>1.) discard; float a; 
        a=pow(1.-d,2.2); a+=pow(max(1.-d*3.,0.),2.)*1.5; // ışık parlaması
        float ay=1.; if(vT>1.5){ highp vec2 p=vK*1.7+fract(vP.xz*.137+vR.xy)*37.; float n=gr(p)*.55+gr(p*2.3+4.)*.30+gr(p*5.1+9.)*.15; a=smoothstep(1.,.25,d+(n-.5)*1.15); ay=.72+.42*dot(vK,vG)*(1.-d*.3)+(n-.5)*.7; } // duman: kabarık kenar, güneş tarafı aydınlık
        highp vec3 se=(vP-cameraPosition)*uSisK*.8; float sis=exp(-min(dot(se,se),20.));
        ${toplam ? 'cik=vec4(vR.rgb*a*vR.w*sis,1.);' : 'vec3 c=vR.rgb*max(ay,.25)*(uGok+uGunesR*.4+texture(uIsik,(vP.xz-uHarita.xy)*uHarita.z).rgb*uGece); \n#ifdef HDR\n cik=vec4(c*.8,a*vR.w);\n#else\n c=c/(c+.6); cik=vec4(sqrt(c),a*vR.w);\n#endif\n'} }` });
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
  dort4(q, n, uv, kat, tip, r) { for (let j = 0; j < 4; j++) { this.p.push(...q[j]); this.n.push(...n[j]); this.u.push(uv[j * 2], uv[j * 2 + 1]); this.k.push(kat, tip); const c = r[0].length ? r[j] : r; this.c.push(c[0], c[1], c[2], 1); } const v = this.v; this.i.push(v, v + 1, v + 3, v + 1, v + 2, v + 3); this.v += 4; }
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
export const DOKU = { astc: false }; // TV ve telefonlarda sıkıştırılmış doku: 5 kat az bellek, çok daha hızlı okuma
const AF = { 5: T.RGBA_ASTC_5x5_Format, 6: T.RGBA_ASTC_6x6_Format };
async function astcOku(a) { const b = await ikili(a), h = new Uint32Array(b, 0, 6), [, w, y, kat, n, bl] = h; let o = 24; const m = []; for (let i = 0; i < n; i++) { const mw = Math.max(1, w >> i), mh = Math.max(1, y >> i), L = Math.ceil(mw / bl) * Math.ceil(mh / bl) * 16 * kat; m.push({ data: new Uint8Array(b, o, L), width: mw, height: mh }); o += L; } return { w, h: y, kat, m, f: AF[bl] }; }
const bosalt = t => { t.onUpdate = () => { for (const m of t.mipmaps) m.data = null; t.onUpdate = null; }; };
export async function doku(a, aniso = 2) {
  if (DOKU.astc && !a.endsWith('b.webp')) try { const k = await astcOku(a.replace('.webp', '.astc')); const t = new T.CompressedTexture(k.m, k.w, k.h, k.f, T.UnsignedByteType); t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = aniso; t.needsUpdate = true; bosalt(t); return t; } catch (e) { console.warn('astc', a); }
  const t = new T.Texture(await resim(a)); t.flipY = false; t.generateMipmaps = true; t.minFilter = T.LinearMipmapLinearFilter; t.anisotropy = aniso; t.premultiplyAlpha = false; t.colorSpace = T.NoColorSpace; t.needsUpdate = true; return t; }
export async function diziDoku(O, aniso) { // sehir.jpg 8x4 kat → 2D dizi; maske alfa kanalına
  if (DOKU.astc) { const k = await astcOku('sehir.astc'); const t = new T.CompressedArrayTexture(k.m, k.w, k.h, k.kat, k.f, T.UnsignedByteType); t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.anisotropy = aniso; t.needsUpdate = true; bosalt(t); return t; }
  const [a, m] = await Promise.all([resim('sehir.jpg'), resim('sehir_m.jpg')]); const c = document.createElement('canvas'); c.width = c.height = O; const x = c.getContext('2d', { willReadFrequently: true }); const veri = new Uint8Array(O * O * 4 * 32); const S = a.width / 8, M = m.width / 8;
  for (let i = 0; i < 32; i++) { const sx = i % 8, sy = i >> 3; x.drawImage(m, sx * M, sy * M, M, M, 0, 0, O, O); const mk = x.getImageData(0, 0, O, O).data; const kop = new Uint8Array(O * O); for (let k = 0; k < O * O; k++) kop[k] = mk[k * 4]; x.drawImage(a, sx * S, sy * S, S, S, 0, 0, O, O); const d = x.getImageData(0, 0, O, O).data; const o = i * O * O * 4; veri.set(d, o); for (let k = 0; k < O * O; k++) veri[o + k * 4 + 3] = kop[k]; if (i % 6 === 5) await new Promise(r => setTimeout(r)); }
  const t = new T.DataArrayTexture(veri, O, O, 32); t.wrapS = t.wrapT = T.RepeatWrapping; t.minFilter = T.LinearMipmapLinearFilter; t.magFilter = T.LinearFilter; t.generateMipmaps = true; t.anisotropy = aniso; t.needsUpdate = true; t.onUpdate = () => { t.image.data = null; t.onUpdate = null; }; return t;
}
