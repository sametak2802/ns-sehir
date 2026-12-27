// NS ŞEHİR — insanlar: gerçek insan modelleri, hareket klipleri, silahlar
import { T, U, insanMlz, sehirMlz, ikili, doku, Yigin, kis, kar, PI, TAU, acFark, rst, sec , yereGolge } from './temel.js';
import { zemin, yakinKutu, isin } from './sehir.js';
import AV from './av.json'; import AN from './an.json';
const KB = 20; export const KLIP = {}; for (const k of AN.klip) KLIP[k.ad] = k; const KARE = AN.klip.reduce((a, k) => a + k.n, 0);
export const TIP = {}; const PAR = AV.par; const kadin = new Set(['p2', 's4', 's5', 's6', 's8']);
const q1 = new T.Quaternion(), v1 = new T.Vector3(), v2 = new T.Vector3(), m1 = new T.Matrix4(), m2 = new T.Matrix4(), bir = new T.Vector3(1, 1, 1);
const elTers = new T.Quaternion(...AN.el).invert();
export async function insanYukle(sahne, ilerle, MAKS = 14) {
  const [bin, har] = await Promise.all([ikili('insan.bin'), ikili('hareket.bin')]); const Q = new Int16Array(har, 0, KARE * KB * 4), PP = new Int16Array(har, KARE * KB * 8, KARE * 3); const ad = Object.keys(AV.av).filter(a => !a.endsWith('_l'));
  const dok = await Promise.all(ad.map(a => doku(a + '.webp', 4).then(t => { ilerle(); return t; })));
  for (let ai = 0; ai < ad.length; ai++) {
    const a = ad[ai], A = AV.av[a]; const geoYap = A => { const g = new T.InstancedBufferGeometry(), f = (C, k, s) => new T.BufferAttribute(new C(bin.slice(A[k][0], A[k][0] + A[k][1] * C.BYTES_PER_ELEMENT)), s);
      g.setAttribute('position', f(Float32Array, 'pos', 3)); const nn = f(Int8Array, 'nor', 3); nn.normalized = true; g.setAttribute('normal', nn); const uu = f(Uint16Array, 'uv', 2); uu.normalized = true; g.setAttribute('uv', uu); g.setAttribute('kemik', f(Uint8Array, 'j', 2)); const ww = f(Uint8Array, 'w', 1); ww.normalized = true; g.setAttribute('agir', ww); g.setIndex(f(Uint16Array, 'i', 1)); return g; };
    const rest = new Float32Array(bin.slice(A.rest[0], A.rest[0] + A.rest[1] * 4)); const RQ = [], RP = [], ters = [], of = [];
    for (let i = 0; i < KB; i++) { const o = i * 12; m1.set(rest[o], rest[o + 1], rest[o + 2], rest[o + 9], rest[o + 3], rest[o + 4], rest[o + 5], rest[o + 10], rest[o + 6], rest[o + 7], rest[o + 8], rest[o + 11], 0, 0, 0, 1); RP.push(new T.Vector3(rest[o + 9], rest[o + 10], rest[o + 11])); RQ.push(new T.Quaternion().setFromRotationMatrix(m1)); ters.push(m1.clone().invert()); }
    for (let i = 0; i < KB; i++) of.push(PAR[i] < 0 ? new T.Vector3() : RP[i].clone().sub(RP[PAR[i]]).applyQuaternion(RQ[PAR[i]].clone().invert()));
    const olc = RP[0].y / .955, pal = new Uint16Array(KB * 3 * KARE * 4), el = new Float32Array(KARE * 7), otur = new Float32Array(KARE * 5), G = Array.from({ length: KB }, () => new T.Vector3()), GQ = Array.from({ length: KB }, () => new T.Quaternion()), hf = T.DataUtils.toHalfFloat;
    // arabaya binme/inme: gövde kapıdan eğilerek geçer, oturunca bacaklar öne uzanır
    const OTU = [KLIP.bin, KLIP.cik], ex = new T.Vector3(1, 0, 0), yum = (a, b, x) => { x = Math.max(0, Math.min(1, (x - a) / (b - a))); return x * x * (3 - 2 * x); };
    // taban düzeltmesi: ayak yere bassın
    for (let k = 0; k < KARE; k++) { let ot = -1; if (OTU.some(c => k >= c.bas && k < c.bas + c.n)) ot = kis((PP[OTU[0].bas * 3 + 1] - PP[k * 3 + 1]) / 8000 / .29, 0, 1); for (let i = 0; i < KB; i++) { const o = (k * KB + i) * 4; GQ[i].set(Q[o] / 32767, Q[o + 1] / 32767, Q[o + 2] / 32767, Q[o + 3] / 32767).normalize(); if (ot > 0) { const f = i >= 14 ? (i % 3 === 2 ? -.18 : -1.12) * yum(.45, 1, ot) : i ? .80 * Math.sin(Math.PI * ot) * (i === 1 ? .6 : 1) - .10 * ot : 0; if (f) GQ[i].premultiply(q1.setFromAxisAngle(ex, f)); } if (i === 0) G[0].set(PP[k * 3] / 8000 * olc, PP[k * 3 + 1] / 8000 * olc, PP[k * 3 + 2] / 8000 * olc); else G[i].copy(of[i]).applyQuaternion(GQ[PAR[i]]).add(G[PAR[i]]); m1.compose(G[i], GQ[i], bir).multiply(ters[i]); const e = m1.elements, p = (k * KB * 3 + i * 3) * 4; for (let r = 0; r < 3; r++) for (let c = 0; c < 4; c++) pal[p + r * 4 + c] = hf(e[c * 4 + r]); }
      const o = k * 7; el[o] = G[13].x; el[o + 1] = G[13].y; el[o + 2] = G[13].z; q1.copy(GQ[13]).multiply(elTers); el[o + 3] = q1.x; el[o + 4] = q1.y; el[o + 5] = q1.z; el[o + 6] = q1.w; const u = k * 5; let ty = 0; for (const g of G) ty = Math.max(ty, g.y); otur[u] = G[0].x; otur[u + 1] = G[0].y; otur[u + 2] = G[0].z; otur[u + 3] = ty; }
    const pt = new T.DataTexture(pal, KB * 3, KARE, T.RGBAFormat, T.HalfFloatType); pt.needsUpdate = true;
    const n = a[0] === 'p' && a.length === 2 ? 2 : MAKS, mlz = insanMlz(dok[ai], pt), gm = yereGolge(pt); const kur = A => { const g = geoYap(A), im = new T.InstancedMesh(g, mlz, n); im.frustumCulled = false; im.count = 0; im.instanceMatrix.setUsage(T.DynamicDrawUsage); const ik = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(T.DynamicDrawUsage), ir = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4).setUsage(T.DynamicDrawUsage); g.setAttribute('iKare', ik); g.setAttribute('iRenk', ir); sahne.add(im); const gi = new T.InstancedMesh(g, gm, n); gi.instanceMatrix = im.instanceMatrix; gi.frustumCulled = false; gi.count = 0; gi.visible = false; gi.renderOrder = 4.3; sahne.add(gi); return { im, ik, ir, n, s: 0, gi }; };
    TIP[a] = { y: kur(A), u: kur(AV.av[a + '_l'] || A), el, otur, kadin: kadin.has(a) }; await new Promise(r => setTimeout(r));
  }
}
// ---- Silahlar
export const SILAH = {
  yumruk: { ad: 'YUMRUK', hasar: 24, ara: .42, menzil: 1.7, el: 1 }, tabanca: { ad: 'TABANCA', hasar: 26, ara: .30, menzil: 60, sapma: .012, sarj: 12, fiyat: 400, mermi: 60 },
  smg: { ad: 'MAKİNELİ', hasar: 15, ara: .085, menzil: 55, sapma: .035, sarj: 30, fiyat: 1500, mermi: 150 }, pompa: { ad: 'POMPALI', hasar: 17, ara: .85, menzil: 26, sapma: .085, sac: 7, sarj: 6, fiyat: 2200, mermi: 30 },
  tufek: { ad: 'TÜFEK', hasar: 30, ara: .125, menzil: 90, sapma: .018, sarj: 30, fiyat: 4500, mermi: 150 }, roket: { ad: 'ROKETATAR', hasar: 0, ara: 1.6, menzil: 120, sapma: 0, sarj: 1, fiyat: 9000, mermi: 5, roket: 1 } };
export const SIRA = Object.keys(SILAH); const silahIm = {};
export function silahKur(sahne) { const K = [.10, .10, .11], M = [.22, .23, .25], A = [.38, .24, .13];
  const tan = { tabanca: Y => { Y.kutu(-.016, .02, -.03, .016, .065, .17, 28, 0, M, 1); Y.kutu(-.014, -.09, -.035, .014, .03, .02, 28, 0, K, 1); }, smg: Y => { Y.kutu(-.025, .0, -.12, .025, .08, .26, 28, 0, K, 1); Y.kutu(-.018, -.2, .06, .018, .0, .11, 28, 0, M, 1); Y.kutu(-.015, -.1, -.03, .015, 0, .02, 28, 0, K, 1); Y.silindir(0, .03, .26, .05, .01, .01, 28, K, 4); }, pompa: Y => { Y.kutu(-.018, .02, -.05, .018, .07, .62, 28, 0, M, 1); Y.kutu(-.026, -.01, .24, .026, .03, .44, 29, 0, A, 1); Y.kutu(-.022, -.06, -.34, .022, .05, -.05, 29, 0, A, 1); }, tufek: Y => { Y.kutu(-.024, .0, -.12, .024, .09, .32, 28, 0, K, 1); Y.kutu(-.012, .035, .32, .012, .06, .60, 28, 0, M, 1); Y.kutu(-.018, -.2, .08, .018, 0, .15, 28, 0, M, 1); Y.kutu(-.02, -.07, -.36, .02, .06, -.12, 28, 0, K, 1); Y.kutu(-.012, .09, 0, .012, .13, .14, 28, 0, M, 1); }, roket: Y => { Y.kutu(-.05, .06, -.55, .05, .16, .6, 28, 0, [.26, .32, .2], 1); Y.kutu(-.07, .04, .6, .07, .18, .74, 28, 0, [.4, .36, .2], 1); Y.kutu(-.014, -.08, -.03, .014, .06, .03, 28, 0, K, 1); } };
  for (const k in tan) { const Y = new Yigin(); tan[k](Y); const im = new T.InstancedMesh(Y.geo(), sehirMlz, 40); im.frustumCulled = false; im.count = 0; im.instanceMatrix.setUsage(T.DynamicDrawUsage); sahne.add(im); silahIm[k] = im; } }

export const insanlar = [];
export class Insan {
  constructor(tip, x, z, ekip = 'sivil') { Object.assign(this, { tip, x, z, y: zemin(x, z), h: rst(TAU), vx: 0, vy: 0, vz: 0, can: 100, ekip, durum: 'yaya', silah: 'yumruk', klip: 'idle', kt: rst(9), eski: 0, gec: 1, hiz: 1, hv: 0, ates: 0, nisan: 0, vurul: 0, olu: 0, gizli: false, t: rst(5), ton: rst(.82, 1.08), yer: true, ai: {} }); this.kadin = TIP[tip]?.kadin; insanlar.push(this); }
  oyna(ad, bas) { if (this.yuzuyor && !this.olu) ad = this.hv > .4 ? 'yuz' : 'sudur'; if (this.kadin && KLIP['f' + ad]) ad = 'f' + ad; if (this.klip === ad) return; this.eski = this.kare(); this.gec = 0; const a = KLIP[this.klip], b = KLIP[ad]; if (bas || !b.hiz || !a.hiz) this.kt = b.hiz || !b.loop || ad === 'yumruk' ? 0 : rst(8); else this.kt = this.kt * a.fps / a.n % 1 * b.n / b.fps; this.klip = ad; }
  kare() { if (this.bis) { const k = KLIP.pedal, f = this.bis.pd || 0; return k.bas + ((f % TAU + TAU) % TAU) / TAU * k.n * .9999; } const k = KLIP[this.klip]; let f = this.kt * k.fps; f = k.loop ? f % k.n : Math.min(f, k.n - 1.001); return k.bas + f; }
  canli(dt) { const k = KLIP[this.klip]; this.kt += dt * (k.hiz ? kis(this.hv / k.hiz, .35, 1.7) : 1); if (this.gec < 1) this.gec = Math.min(1, this.gec + dt * 7); if (this.vurul > 0) this.vurul -= dt * 4; }
  // yürüme hızına göre klip seç
  yuruyus() { const s = this.hv, n = this.nisan > 0; if (n) this.oyna(s > 2.4 ? 'nisankos' : s > .4 ? 'nisanyuru' : 'nisan'); else this.oyna(s > 4.7 ? 'depar' : s > 2.35 ? 'kos' : s > .2 ? 'yuru' : 'idle'); }
}
// insan – bina çarpışması
export const KATI = { arac: null };
export function insanIt(p, r = .32) { if (KATI.arac && !p.olu && !p.mesgul) { KATI.arac(p, r); KATI.esya(p, r); KATI.insan(p); } for (const k of yakinKutu(p.x, p.z, r)) { if (p.y > k.h - .1) continue; if (k.c !== undefined && p.y > k.c - .6 && p.x > k.x0 && p.x < k.x1 && p.z > k.z0 && p.z < k.z1) { const e = r + .36; if (k.x1 - k.x0 > 3) { p.x = kis(p.x, k.x0 + e, k.x1 - e); p.z = kis(p.z, k.z0 + e, k.z1 - e); } continue; } const a = p.x + r - k.x0, b = k.x1 - p.x + r, c = p.z + r - k.z0, d = k.z1 - p.z + r, m = Math.min(a, b, c, d); if (m > 3 && k.tur !== 1 && k.tur !== 3) { } if (m === a) p.x -= a; else if (m === b) p.x += b; else if (m === c) p.z -= c; else p.z += d; p.carp = 1; } }
export function elKonum(p, o) { const t = TIP[p.tip], f = (p.kare() | 0) * 7, s = Math.sin(p.h), c = Math.cos(p.h), x = t.el[f], y = t.el[f + 1], z = t.el[f + 2]; o.set(p.x + x * c + z * s, p.y + y, p.z - x * s + z * c); return o; }
const bE = new T.Euler(0, 0, 0, 'YXZ'), yq = new T.Quaternion(), YE = new T.Vector3(0, 1, 0), egq = new T.Quaternion(), XE = new T.Vector3(1, 0, 0);
export function insanCiz(G) { // G: görünüm {x,y,z,icinde()}
  for (const k in TIP) TIP[k].y.s = TIP[k].u.s = 0; const g = {}; for (const k in silahIm) g[k] = 0; U_golge.length = 0;
  for (const p of insanlar) { if (p.gizli && p.gizli !== 2 || p.bis && p.bis === G.goz) continue; const T1 = TIP[p.tip]; const yak = (G.x - p.x) ** 2 + (G.z - p.z) ** 2; if (yak > 16900 * AY.uzak || !G.icinde(p.x, p.y + .9, p.z, 1.3)) continue; const L = yak > AY.lod ? T1.u : T1.y, i = L.s; if (i >= L.n) continue; L.s++;
    if (p.bis) yq.setFromEuler(bE.set(p.bis.egY || 0, p.bis.h, p.bis.egZ, 'YXZ')); else yq.setFromAxisAngle(YE, p.h); if (p.egim) { egq.setFromAxisAngle(XE, p.egim); yq.multiply(egq); } v1.set(p.x, p.y, p.z); m1.compose(v1, yq, bir); m1.toArray(L.im.instanceMatrix.array, i * 16);
    const f = p.kare(), a = L.ik.array; if (p.gec < 1) { a[i * 4] = p.eski | 0; a[i * 4 + 1] = f | 0; a[i * 4 + 2] = p.gec; } else { const k = KLIP[p.klip], n = (f | 0) + 1; a[i * 4] = f | 0; a[i * 4 + 1] = n >= k.bas + k.n ? (k.loop ? k.bas : n - 1) : n; a[i * 4 + 2] = f % 1; }
    const r = L.ir.array, t = p.ton; r[i * 4] = t; r[i * 4 + 1] = t; r[i * 4 + 2] = t; r[i * 4 + 3] = Math.max(0, p.vurul);
    if (!p.yuzuyor) U_golge.push(p.x, p.y, p.z, p.olu ? .75 : .42);
    const W = silahIm[p.silah]; if (W && !p.olu && !p.silahsiz && !p.yuzuyor && !p.mesgul && yak < 6400 && g[p.silah] < 40) { const o = (f | 0) * 7, e = T1.el; q1.set(e[o + 3], e[o + 4], e[o + 5], e[o + 6]); if (p.nisan > 0) q1.identity(); v2.set(e[o], e[o + 1] + .02, e[o + 2] + .05); m2.compose(v2, q1, bir); m2.premultiply(m1); m2.toArray(W.instanceMatrix.array, g[p.silah]++ * 16); } }
  for (const k in TIP) for (const t of [TIP[k].y, TIP[k].u]) { const n = t.s; t.im.count = n; t.im.visible = n > 0; t.gi.count = n; t.gi.visible = n > 0 && (AY.insG > 1 || t === TIP[k].y); if (n) for (const [a, b] of [[t.im.instanceMatrix, 16], [t.ik, 4], [t.ir, 4]]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * b); a.needsUpdate = true; } }
  for (const k in silahIm) { const w = silahIm[k]; w.count = g[k]; w.visible = g[k] > 0; if (g[k]) { w.instanceMatrix.clearUpdateRanges(); w.instanceMatrix.addUpdateRange(0, g[k] * 16); w.instanceMatrix.needsUpdate = true; } }
}
export const U_golge = []; export const AY = { uzak: 1, lod: 1500, arac0: 150, aracN: 2, arac1: 900, teker0: 170, golge: 2000, insG: 1 };
