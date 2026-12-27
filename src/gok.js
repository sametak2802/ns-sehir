// NS ŞEHİR — gökyüzü: hacmi hesaplanmış bulut panoraması (R sabah, G öğle, B akşam ışığı, A örtme). Köşede renk geçişi, piksel başına tek doku
import { T, U, DEF, RENK_G, PI, kis } from './temel.js';
U.uGokD = { value: null }; U.uBulL = { value: new T.Vector3(0, 1, 0) };
export function gokMesh() {
  const NA = 72, EL = [-90, -12, -3, 0, .6, 1.4, 2.6, 4, 6, 8.5, 12, 16, 21, 27, 34, 42, 52, 64, 78, 90], p = [], u = [], ix = [];
  for (const e of EL) for (let i = 0; i <= NA; i++) { const a = i / NA * PI * 2, r = e * PI / 180; p.push(Math.cos(r) * Math.cos(a), Math.sin(r), Math.cos(r) * Math.sin(a)); u.push(i / NA, 1 - Math.pow(Math.max(0, e) / 90, 1 / 1.55)); }
  for (let j = 0; j < EL.length - 1; j++) for (let i = 0; i < NA; i++) { const a = j * (NA + 1) + i, b = a + NA + 1; ix.push(a, a + 1, b, b, a + 1, b + 1); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setAttribute('uv', new T.Float32BufferAttribute(u, 2)); g.setIndex(ix);
  const m = new T.Mesh(g, new T.ShaderMaterial({ defines: DEF, uniforms: U, side: T.DoubleSide, depthWrite: false, glslVersion: T.GLSL3, vertexShader: `#define QP ${DEF.TURBO ? "mediump" : "highp"}
  uniform QP vec3 uGunes,uGunesR,uSis,uZenit,uBulL; uniform QP float uIslak,uGece; out vec3 vD; out vec2 vU; out QP vec3 vK,vG,vO;
  void main(){ vD=position; vU=uv; float y=max(position.y,0.); float q=1.-y; float a=pow(q,9.)*.80+pow(q,2.6)*.20; vK=mix(uZenit,uSis,a); float s=max(dot(position,uGunes),0.); vK+=uGunesR*(pow(s,5.)*.035)*(1.-uIslak*.8);
    float puslu=exp(-pow(y*20.,1.15)); vG=uGunesR*(.30+.10*pow(s,3.))*(1.-puslu*.55)*(1.-uIslak*.7); vO=(uZenit*.30+uSis*.24)*(1.-puslu*.4)+vK*puslu*.65; vO*=1.-uIslak*.3;
    vec4 p=projectionMatrix*mat4(mat3(viewMatrix))*vec4(position*900.,1.); gl_Position=p.xyww; gl_Position.z*=.99999; }`, fragmentShader: `precision ${DEF.TURBO ? 'mediump' : 'highp'} float; ` + RENK_G + `
  uniform vec3 uGunes,uGunesR,uSis,uZenit,uBulL; uniform highp float uZaman; uniform float uGece,uIslak,uPoz; uniform sampler2D uGokD; in highp vec3 vD; in highp vec2 vU; in vec3 vK,vG,vO; out vec4 c;
  void main(){ vec3 d=normalize(vD),k=vK; float g=max(dot(d,uGunes),0.),g64=0.; if(g>.9){ g64=g*g; g64*=g64; g64*=g64; g64*=g64; g64*=g64; g64*=g64; } k+=uGunesR*(smoothstep(.9984,.9994,g)*6.+g64*.16)*(1.-uIslak*.8);
    vec4 b=texture(uGokD,vU); float L=dot(b.rgb,uBulL);
    if(uGece>.75){ highp vec2 q=vD.xz/(vD.y+.35)*34.; highp vec2 h=floor(q); vec2 s=fract(q)-.5; highp vec2 r2=fract(sin(vec2(dot(h,vec2(12.7,31.1)),dot(h,vec2(26.9,18.3))))*437.58); float yz=step(.88,float(r2.x))*smoothstep(.10,.02,length(s-(vec2(r2)-.5)*.7))*step(.02,d.y); k+=yz*(uGece-.75)*5.*(.4+float(r2.y))*(1.-uIslak); float m=dot(d,vec3(-.5178,.6329,-.5754)); k+=vec3(.9,.93,1.)*(smoothstep(.9988,.9993,m)*uGece*1.6)+vec3(.05,.06,.08)*(uGece*smoothstep(.97,1.,m)); }
    vec3 bc=vG*(L*L*.35+L*.75)+vO*(.55+.45*b.g); k=mix(k,bc,b.a*(1.-uIslak*.6)); if(uIslak>.01) k=mix(k,uSis*(.62+.38*b.g),uIslak*.82);
    k*=uPoz;
#ifdef HDR
    c=vec4(k,1.);
#else
    c=vec4(RENK(k),1.);
#endif
  }` })); m.frustumCulled = false; m.renderOrder = 3; return m;
}
export function bulutIsik(saat) { const a = kis((saat - 6) / 12 * PI, .34, PI - .34), v = U.uBulL.value; if (saat < 5.5 || saat > 18.5) { v.set(.1, .6, .3); return; } const y = PI / 2; if (a < y) { const t = (a - .34) / (y - .34); v.set(1 - t, t, 0); } else { const t = (a - y) / (PI - .34 - y); v.set(0, 1 - t, t); } }
