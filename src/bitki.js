// NS ŞEHİR — bitkiler: palmiyeler (örnekli, üç ayrıntı düzeyi). Atlas: dl/yaprak.py
import { T, Yigin, yaprakMlz, tohum, kis, PI, TAU } from './temel.js';
import { D } from './sehir.js';
export const YAP = { A: [.022, .328, .012, .652], B: [.344, .666, .008, .652], C: [.672, .994, .03, .645] }; // küme köşeleri u0,u1,v0,v1
const DV = .835, DG = .158, DU = .852, KB = [.872, .996, .68, .996];
const R = tohum(911), rr = (a, b) => a + (b - a) * R(), nrm = v => { const L = Math.hypot(...v) || 1; return v.map(a => a / L); };
// tek dal: kökten uca kavislenir, iki yaprak kanadı aşağı sarkar
function dal(Y, kok, a, e0, L, w, sg, kiv, kat, renk, rz, tek) {
  const u = [Math.cos(a), Math.sin(a)], s0 = [-u[1], u[0]], P = [], N = []; let r = 0, h = 0; const don = rr(-.25, .25);
  for (let i = 0; i <= sg; i++) { const t = i / sg, e = e0 - kiv * Math.pow(t, 1.25); P.push([kok[0] + u[0] * r + s0[0] * don * t * t * L * .3, kok[1] + h, kok[2] + u[1] * r + s0[1] * don * t * t * L * .3, t]); N.push([-Math.sin(e) * u[0], Math.cos(e), -Math.sin(e) * u[1]]); r += Math.cos(e) * L / sg; h += Math.sin(e) * L / sg; }
  const ZF = t => { const K = [[0, .38], [.2, .78], [.4, 1], [.6, .93], [.8, .66], [1, .36]]; let i = Math.min(4, t * 5 | 0); const f = t * 5 - i; return (K[i][1] + (K[i + 1][1] - K[i][1]) * f) * (sg < 5 ? sg < 3 ? 1.12 : 1.05 : 1); }, en = P.map(p => Math.min(1, ZF(p[3]))); // kart yaprağın biçimine oturur: boş alan boyanmaz
  const yan = (i, s) => { const p = P[i], n = N[i], q = w * en[i] * (tek ? 1 : Math.cos(kat)), d = tek ? 0 : w * en[i] * Math.sin(kat); return [p[0] + s0[0] * s * q - n[0] * d, p[1] - n[1] * d, p[2] + s0[1] * s * q - n[2] * d]; };
  for (let i = 0; i < sg; i++) { const t0 = i / sg, t1 = (i + 1) / sg, g0 = .52 + .48 * Math.min(1, t0 * 1.8 + .1), g1 = .52 + .48 * Math.min(1, t1 * 1.8 + .1), W0 = rz * (.35 + t0 * .65), W1 = rz * (.35 + t1 * .65);
    for (const s of tek ? [0] : [1, -1]) { const A = tek ? yan(i, -1) : P[i], B = tek ? yan(i + 1, -1) : P[i + 1], C = yan(i + 1, tek ? 1 : s), E = yan(i, tek ? 1 : s), va = tek ? DV - DG * en[i] : DV, vb = tek ? DV - DG * en[i + 1] : DV, vc = tek ? DV + DG * en[i + 1] : DV + DG * s * en[i + 1], vd = tek ? DV + DG * en[i] : DV + DG * s * en[i], n0 = N[i], nn = nrm([n0[0] * .5 + u[0] * .45 + s0[0] * s * .35, n0[1] * .55 + .25, n0[2] * .5 + u[1] * .45 + s0[1] * s * .35]);
      const c = (g, W) => [renk[0] * g, renk[1] * g, renk[2] * g, W], q = [[A, t0, va, c(g0, W0)], [B, t1, vb, c(g1, W1)], [C, t1, vc, c(g1, W1)], [E, t0, vd, c(g0, W0)]]; for (const [p, uu, vv, cc] of q) { Y.p.push(p[0], p[1], p[2]); Y.n.push(...nn); Y.u.push(uu * DU, vv); Y.k.push(0, 0); Y.c.push(...cc); } const v = Y.v; Y.i.push(v, v + 1, v + 2, v, v + 2, v + 3); Y.v += 4; } }
}
function govde(Y, H, ex, ez, kn, sg) { // hafif eğri, halkalı gövde
  const yer = t => [ex * t * t, H * t, ez * t * t], cap = t => .235 * (1 - t) ** 6 + .175 - .055 * t; for (let j = 0; j < sg; j++) { const t0 = j / sg, t1 = (j + 1) / sg, a = yer(t0), b = yer(t1), r0 = cap(t0), r1 = cap(t1); for (let i = 0; i < kn; i++) { const q = i / kn * TAU, w = (i + 1) / kn * TAU, g = .80 + .2 * t0, V = [KB[3] - (KB[3] - KB[2]) * (sg > 3 ? (j % 2 ? 1 : 0) : 0), KB[3] - (KB[3] - KB[2]) * (sg > 3 ? (j % 2 ? 0 : 1) : 1)], n = z => [Math.cos(z), .05, Math.sin(z)]; for (const [p, r, z, v, uu, t] of [[a, r0, q, V[0], 0, t0], [a, r0, w, V[0], 1, t0], [b, r1, w, V[1], 1, t1], [b, r1, q, V[1], 0, t1]]) { Y.p.push(p[0] + Math.cos(z) * r, p[1] - (t === 0 ? .3 : 0), p[2] + Math.sin(z) * r); Y.n.push(...n(z)); const m = (i + uu) / kn; Y.u.push(KB[0] + (KB[1] - KB[0]) * (m < .5 ? m * 2 : 2 - m * 2), v); Y.k.push(0, 0); Y.c.push(g, g, g, .34 * t * t); } const k = Y.v; Y.i.push(k, k + 2, k + 1, k, k + 3, k + 2); Y.v += 4; } } return yer(1); }
const TIP = [[8.4, .5, .3], [10.2, -.9, .5], [12.4, .7, -1.1], [7.2, -1.3, -.6]];
function palm([H, ex, ez], d, tohumNo) {
  const Y = new Yigin(), tepe = govde(Y, H, ex, ez, d === 0 ? 7 : d === 1 ? 4 : 3, d === 0 ? 8 : d === 1 ? 4 : 2); const halka = (n, e, L, kiv, g, ks) => { for (let i = 0; i < n; i++) { const a = (i + rr(-.22, .22)) / n * TAU + e * 3 + tohumNo, y = rr(.92, 1.08), f = rr(.84, 1.08); dal(Y, [tepe[0], tepe[1] + ks, tepe[2]], a, e + rr(-.10, .10), L * y, .74 * (d === 0 ? 1 : d === 1 ? 1.16 : 1.5), d === 0 ? 5 : d === 1 ? 3 : 2, kiv * rr(.85, 1.15), .62, [g[0] * f, g[1] * f, g[2] * f], .5, d === 2); } };
  const Y1 = [.86, .92, .80], Y2 = [.76, .84, .72], Y3 = [.68, .70, .55], KU = [.72, .52, .34];
  if (d === 0) { halka(6, 1.18, 2.9, 1.15, Y1, .10); halka(8, .74, 3.4, 1.35, Y1, .05); halka(8, .28, 3.5, 1.30, Y2, 0); halka(6, -.18, 3.2, 1.05, Y3, -.06); halka(4, -.85, 2.3, .55, KU, -.14); }
  else if (d === 1) { halka(4, 1.05, 3.1, 1.25, Y1, .08); halka(6, .50, 3.4, 1.35, Y1, 0); halka(4, -.06, 3.2, 1.15, Y3, -.06); }
  else { halka(3, .95, 3.1, 1.2, Y1, .05); halka(4, .34, 3.3, 1.35, Y2, 0); }
  return Y.geo(true);
}
const IM = [[], [], []]; let geoG = [];
export function palmKur(sahne) { TIP.forEach((t, i) => { for (let d = 0; d < 3; d++) { const g = palm(t, d, i * .7); if (d === 1) geoG.push(g); const im = new T.InstancedMesh(g, yaprakMlz, d === 0 ? 60 : 170); im.frustumCulled = false; im.count = 0; im.instanceMatrix.setUsage(T.DynamicDrawUsage); im.renderOrder = 2; sahne.add(im); IM[d].push(im); } }); }
export const palmGeo = () => geoG;
export const palmMat = (p, d, o) => { const b = p.b, s = Math.sin(p.h) * b, c = Math.cos(p.h) * b, k = o * 16; d[k] = c; d[k + 1] = 0; d[k + 2] = -s; d[k + 3] = 0; d[k + 4] = (p.ex || 0) * b; d[k + 5] = b * (p.dk || 1); d[k + 6] = (p.ez || 0) * b; d[k + 7] = 0; d[k + 8] = s; d[k + 9] = 0; d[k + 10] = c; d[k + 11] = 0; d[k + 12] = p.x; d[k + 13] = p.y; d[k + 14] = p.z; d[k + 15] = 1; };
export function palmCiz(G, uzak, lod) { const n = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]], L = lod; for (const p of D.palm) { const d = (G.x - p.x) ** 2 + (G.z - p.z) ** 2; if (d > uzak * uzak || !G.icinde(p.x, p.y + 6 * p.b, p.z, 8 * p.b)) continue; let k = d < L[0] ? 0 : d < L[1] ? 1 : 2; if (k === 0 && n[0][p.t] >= 60) k = 1; const im = IM[k][p.t], i = n[k][p.t]; if (i >= (k ? 170 : 60)) continue; n[k][p.t]++; palmMat(p, im.instanceMatrix.array, i); }
  for (let k = 0; k < 3; k++) for (let t = 0; t < 4; t++) { const im = IM[k][t], c = n[k][t]; im.count = c; im.visible = c > 0; if (c) { im.instanceMatrix.clearUpdateRanges(); im.instanceMatrix.addUpdateRange(0, c * 16); im.instanceMatrix.needsUpdate = true; } } }
