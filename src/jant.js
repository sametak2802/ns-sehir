// NS ŞEHİR — tekerlekler: bütün lastik ve jantlar burada çizilir. Eksen her zaman tam X, merkez tam ortada, yarıçap 1 (genişlik metre)
import { T, TAU } from './temel.js';
// malzeme: renk (karekök uzayında) ve parlaklık; eksi parlaklık = aracın jant rengini alır
const LAS = [.165, .165, .17, .12], YAN = [.20, .20, .205, .2], AL = [1, 1, 1, -.78], KROM = [.86, .87, .88, .86], DISK = [.52, .52, .53, .5], SIY = [.085, .085, .09, .05], KOYU = [.24, .24, .25, .55], BYZ = [.86, .85, .80, .25], KAL = [.55, .10, .08, .5];
const kr = (a, b, t) => a.map((v, i) => v + (b[i] - v) * t);
class Oy { constructor() { this.p = []; this.n = []; this.c = []; this.i = []; }
  k(p, n, c) { this.p.push(...p); this.n.push(...n); this.c.push(...c); return this.p.length / 3 - 1; }
  uc(a, b, c, r, D) { const u = b.map((v, i) => v - a[i]), w = c.map((v, i) => v - a[i]); let n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; const L = Math.hypot(...n) || 1; n = n.map(v => v / L); if (D && n[0] * D[0] + n[1] * D[1] + n[2] * D[2] < 0) n = n.map(v => -v); this.i.push(this.k(a, n, r), this.k(b, n, r), this.k(c, n, r)); }
  dort(a, b, c, d, r, D) { this.uc(a, b, c, r, D); this.uc(a, c, d, r, D); }
  // profil: [x, yarıçap, malzeme] noktaları; sirali noktalar arası yüzey döndürülür. sert: her parça kendi düz normaliyle
  torna(pr, s, sert) { for (let j = 0; j < pr.length - 1; j++) { const [x0, r0, m0] = pr[j], [x1, r1] = pr[j + 1], m1 = pr[j][3] || m0; const nr = j2 => { const A = pr[Math.max(0, j2 - 1)], B = pr[Math.min(pr.length - 1, j2 + 1)]; return sert ? [r0 - r1, x1 - x0] : [A[1] - B[1], B[0] - A[0]]; }; const N = [nr(j), nr(j + 1)].map(([a, b]) => { const L = Math.hypot(a, b) || 1; return [a / L, b / L]; }); const t = this.p.length / 3; for (let k = 0; k <= s; k++) { const a = k / s * TAU, c = Math.cos(a), q = Math.sin(a); this.k([x0, r0 * c, r0 * q], [N[0][0], N[0][1] * c, N[0][1] * q], m0); this.k([x1, r1 * c, r1 * q], [N[1][0], N[1][1] * c, N[1][1] * q], m1); } for (let k = 0; k < s; k++) { const o = t + k * 2; this.i.push(o, o + 1, o + 3, o, o + 3, o + 2); } } }
  // kol: açı, iç/dış yarıçap, iç/dış yarım en, iç/dış ön x, kalınlık, malzeme, dış uçta açı kayması
  kol(a, r0, r1, w0, w1, x0, x1, kal, m, kay = 0, sirt = .012) { const P = (r, w, x, ka) => { const c = Math.cos(a + ka), s = Math.sin(a + ka); return [x, r * c - w * s, r * s + w * c]; }; const A = P(r0, -w0, x0, 0), B = P(r0, w0, x0, 0), C = P(r1, w1, x1, kay), D = P(r1, -w1, x1, kay), E = P(r0, 0, x0 + sirt, 0), F = P(r1, 0, x1 + sirt, kay), g = p => [p[0] - kal, p[1], p[2]]; const ON = [1, 0, 0], T0 = [0, -Math.sin(a), Math.cos(a)], T1 = T0.map(v => -v); this.dort(A, D, F, E, m, ON); this.dort(E, F, C, B, m, ON); const y = kr(m, [m[0] * .55, m[1] * .55, m[2] * .55, m[3]], 1); this.dort(g(A), g(D), D, A, y, T1); this.dort(B, C, g(C), g(B), y, T0); }
  // üçgen yönünü köşe normaline uydur
  duzelt() { const p = this.p, n = this.n, I = this.i; for (let t = 0; t < I.length; t += 3) { const [a, b, c] = [I[t] * 3, I[t + 1] * 3, I[t + 2] * 3], u = [0, 1, 2].map(i => p[b + i] - p[a + i]), w = [0, 1, 2].map(i => p[c + i] - p[a + i]); const g = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]]; if (g[0] * (n[a] + n[b] + n[c]) + g[1] * (n[a + 1] + n[b + 1] + n[c + 1]) + g[2] * (n[a + 2] + n[b + 2] + n[c + 2]) < 0) { const k = I[t + 1]; I[t + 1] = I[t + 2]; I[t + 2] = k; } } }
  geo() { this.duzelt(); const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.BufferAttribute(new Float32Array(this.p), 3)); g.setAttribute('normal', new T.BufferAttribute(new Float32Array(this.n), 3)); g.setAttribute('aT', new T.BufferAttribute(new Float32Array(this.c), 4)); g.setIndex(this.i); return g; } }
// gi: göbek/kol tanımları. jr: jant yarıçapı oranı, cuk: göbeğin dış yüzden derinliği
const S = {
  bes: { jr: .66, cuk: .035, kol: (Y, X) => { for (let i = 0; i < 5; i++) Y.kol(i / 5 * TAU, .13, .60, .115, .085, X - .03, X - .006, .05, AL); }, ort: .55 },
  cift: { jr: .72, cuk: .03, kol: (Y, X) => { for (let i = 0; i < 7; i++) for (const k of [-1, 1]) Y.kol(i / 7 * TAU + k * .085, .14, .67, .042, .032, X - .026, X - .004, .045, AL, k * .075); }, ort: .5 },
  super: { jr: .75, cuk: .05, kol: (Y, X) => { for (let i = 0; i < 5; i++) { Y.kol(i / 5 * TAU, .14, .40, .075, .055, X - .055, X - .03, .05, AL); for (const k of [-1, 1]) Y.kol(i / 5 * TAU + k * .06, .36, .71, .038, .034, X - .034, X - .004, .05, AL, k * .16); } }, ort: .46, kal: 1 },
  alti: { jr: .73, cuk: .045, kol: (Y, X) => { for (let i = 0; i < 6; i++) Y.kol(i / 6 * TAU, .13, .69, .078, .056, X - .05, X - .005, .05, AL); }, ort: .48, kal: 1 },
  derin: { jr: .68, cuk: .085, kol: (Y, X) => { for (let i = 0; i < 8; i++) Y.kol(i / 8 * TAU, .13, .58, .050, .066, X - .07, X - .085, .04, AL); }, ort: .55, dudak: KROM },
  kas: { jr: .64, cuk: .07, kol: (Y, X) => { for (let i = 0; i < 5; i++) Y.kol(i / 5 * TAU, .12, .55, .10, .135, X - .05, X - .065, .05, AL, 0, .018); }, ort: .6, dudak: KROM },
  kapak: { jr: .64, sac: 1, ort: .7 }, beyaz: { jr: .60, sac: 2, ort: .8 }, agir: { jr: .62, sac: 3, ort: .6 } };
export const TIPLER = Object.keys(S);
function kur(ad, kd) { // kd 0 yakın, 1 uzak, 2 hızlı dönüş (kollar bulanık)
  const t = S[ad], Y = new Oy(), W = .11, jr = t.jr, s = kd === 1 ? 12 : 28; // genişlik 0.22 m için kurulur, örnekte ölçeklenir
  const yan = ad === 'beyaz' ? BYZ : YAN;
  if (kd === 1) Y.torna([[-W * .8, jr, SIY], [-W, .9, LAS], [-W * .8, 1, LAS], [W * .8, 1, LAS], [W, .9, YAN], [W * .86, jr, yan]], s);
  else { Y.torna([[-W * .72, jr * .98, YAN], [-W * .98, (1 + jr) / 2, YAN], [-W * .97, .92, LAS], [-W * .80, .985, LAS], [-W * .5, 1, LAS], [W * .5, 1, LAS], [W * .80, .985, LAS], [W * .97, .92, YAN]], s); Y.torna(ad === 'beyaz' ? [[W * .97, .92, YAN], [W, .86, YAN], [W, .86, BYZ], [W * .99, jr + .07, BYZ], [W * .97, jr + .07, YAN], [W * .88, jr, YAN]] : [[W * .97, .92, YAN], [W * 1.0, (1 + jr) / 2 + .03, YAN], [W * .98, jr + .05, YAN], [W * .88, jr, YAN]], s); }
  const dud = t.dudak || (t.sac ? (t.sac === 3 ? KOYU : KROM) : AL), X = W * .84, ic = X - (t.cuk || .03) - .05;
  if (t.sac) { // sac jant ve kapak
    const G = t.sac === 3 ? [.62, .62, .62, .45] : ad === 'kapak' ? [.62, .63, .64, .6] : KROM; const pr = t.sac === 3 ? [[X, jr, G], [X - .012, jr - .05, G], [X - .055, jr - .12, G], [X - .03, .34, G], [X + .02, .30, G], [X + .035, .22, KOYU], [X + .04, 0, KOYU]] : [[X, jr, dud], [X - .012, jr - .04, dud], [X - .035, jr - .09, G], [X - .02, .40, G], [X + .004, .34, KROM], [X + .028, .20, KROM], [X + .036, 0, KROM]]; Y.torna(kd === 1 ? pr.filter((_, i) => i % 2 === 0) : pr, s);
    if (kd === 0) for (let i = 0; i < 8; i++) { const a = i / 8 * TAU, c = Math.cos(a), q = Math.sin(a), r0 = t.sac === 3 ? .42 : .45, r1 = r0 + .07, w = .035, x = X - (t.sac === 3 ? .034 : .019); const P = (r, k, xx) => [xx, r * c - k * q, r * q + k * c]; Y.dort(P(r0, -w, x), P(r1, -w, x), P(r1, w, x), P(r0, w, x), SIY, [1, 0, 0]); }
  } else {
    const kol = [t.ort * .9, t.ort * .9, t.ort * .92, -.7], bul = kr(SIY, kol, t.ort);
    if (kd === 1) { Y.torna([[X, jr, dud], [X - .02, jr - .07, dud], [X - .02, jr - .07, [.3 + t.ort * .3, .3 + t.ort * .3, .32 + t.ort * .3, -.5]], [X - .03, 0, [.62, .62, .63, -.6]]], s); }
    else { Y.torna([[X, jr, dud], [X + .003, jr - .025, dud], [X - .012, jr - .05, dud], [ic, jr - .065, KOYU], [ic - .03, jr - .08, SIY], [ic - .03, 0, SIY]], s, true); // jant çanağı
      Y.torna([[ic - .012, jr - .14, DISK], [ic - .012, .20, DISK]], s, true); // fren diski
      if (kd === 0) { t.kol(Y, X); Y.kol(2.2, .34, jr - .10, .13, .16, ic + .012, ic + .012, .03, t.kal ? KAL : KOYU); } else { const m = c => [c, c, c * 1.02, -.6]; Y.torna([[X - .006, jr - .05, m(t.ort * .62 + .16)], [X - .022, .42, m(t.ort * .72 + .16)], [X - (t.cuk || .03), .16, m(.8)]], s); }
      Y.torna([[X - (t.cuk || .03) - .02, .165, AL], [X - (t.cuk || .03) + .006, .15, AL], [X - (t.cuk || .03) + .012, .10, KOYU], [X - (t.cuk || .03) + .016, 0, KOYU]], kd ? 14 : 14); }
  }
  if (kd !== 1) Y.torna([[-W * .60, .02, SIY], [-W * .72, jr, SIY]], s, true); // arka yüz
  return Y.geo(); }
// gövde modeli → jant tipi, ön/arka yarıçap, ön/arka dış yüz x, genişlik, ön/arka aks z, jant rengi
export const JANT = {
  astra: ['bes', .30, .30, .80, .80, .19, 1.29, -1.33, .60], taksi: ['bes', .30, .30, .80, .80, .19, 1.29, -1.33, .55], audi: ['cift', .33, .33, .90, .90, .235, 1.34, -1.29, .66], polis: ['cift', .33, .33, .90, .90, .235, 1.34, -1.29, .66],
  camaro: ['kas', .33, .335, .90, .90, .235, 1.43, -1.36, .20], charger: ['kas', .345, .35, .90, .90, .24, 1.64, -1.30, .55], dogan: ['kapak', .285, .29, .80, .80, .175, 1.31, -1.22, .5], evo: ['alti', .32, .32, .89, .90, .24, 1.30, -1.31, .05],
  murat: ['kapak', .30, .30, .71, .72, .165, 1.38, -1.07, .5], r34: ['alti', .325, .33, .90, .905, .25, 1.33, -1.37, .10], saratoga: ['beyaz', .33, .335, .92, .90, .19, 1.86, -1.27, .7], supra: ['super', .32, .325, .88, .885, .24, 1.32, -1.24, .62],
  z32: ['super', .32, .32, .895, .905, .25, 1.22, -1.21, .60], ae86: ['derin', .305, .305, .81, .83, .20, 1.23, -1.14, .06], spor: ['super', .355, .37, 1.10, 1.11, .27, 1.49, -1.31, .12], suv: ['alti', .36, .36, .965, .965, .25, 1.34, -1.37, .45],
  pickup: ['kas', .42, .42, 1.05, 1.05, .25, 1.87, -1.64, .14], bus: ['agir', .43, .43, .92, .92, .24, 2.35, -2.07, .5], amb: ['agir', .34, .34, .87, .87, .19, 2.20, -1.37, .5] };
const YG = {};
export function jantYukle(sahne, mlz) { for (const ad of TIPLER) YG[ad] = [0, 1, 2].map(kd => { const n = [32, 96, 32][kd], g = kur(ad, kd), im = new T.InstancedMesh(g, mlz, n); im.frustumCulled = false; im.count = 0; im.visible = false; im.instanceMatrix.setUsage(T.DynamicDrawUsage); const ir = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4); ir.setUsage(T.DynamicDrawUsage); g.setAttribute('iRenk', ir); sahne.add(im); return { im, ir, n: 0, max: n }; }); return YG; }
const e = new T.Euler(0, 0, 0, 'YXZ'), q = new T.Quaternion(), v = new T.Vector3(), sc = new T.Vector3(), mt = new T.Matrix4();
export const jantSifir = () => { for (const k in YG) for (const g of YG[k]) g.n = 0; };
export function jantKoy(a, m0, yakin) { const J = JANT[a.t.m]; if (!J) return; const hizli = Math.abs(a.vf) > 9.5, G = YG[J[0]][yakin ? (hizli ? 2 : 0) : 1], c = a.patladi ? .02 : a.jr ?? J[8]; for (let j = 0; j < 4 && G.n < G.max; j++) { const on = j < 2, k = j & 1 ? -1 : 1, r = J[on ? 1 : 2], y = on ? -a.dir * .5 : 0; e.set(k < 0 ? -a.tk : a.tk, k < 0 ? y + Math.PI : y, 0, 'YXZ'); q.setFromEuler(e); sc.set(J[5] / .22, r, r); v.set(k * (J[on ? 3 : 4] - J[5] / 2), r, J[on ? 6 : 7]); mt.compose(v, q, sc).premultiply(m0); mt.toArray(G.im.instanceMatrix.array, G.n * 16); G.ir.array[G.n * 4] = G.ir.array[G.n * 4 + 1] = c; G.ir.array[G.n * 4 + 2] = c * 1.03; G.ir.array[G.n * 4 + 3] = a.patladi ? 1 : 0; G.n++; } }
export function jantBitir(ayar) { for (const k in YG) for (const g of YG[k]) { ayar(g.im, g.n); if (g.n) { g.ir.clearUpdateRanges(); g.ir.addUpdateRange(0, g.n * 4); g.ir.needsUpdate = true; } } }
