// NS ŞEHİR — telefondan gelen kamera dönüşü. Paketler düzensiz gelse de ekrandaki dönüş akıcı olur:
// 1) her paket parmağın o açıda olduğu ZAMANI taşır, ekran bu zaman çizgisini çok az geriden izler (gecikme ağa göre ayarlanır)
// 2) paket gecikirse son hızla dönmeye devam eder, geç gelen paketle arasındaki fark yavaşça kapanır
// 3) son yumuşatma yay denklemiyle, geçen süreye göre çözülür; 20, 30 ya da 60 karede aynı hareket çıkar
import { kis } from './temel.js';
const YAY = 40, ADIM = 8.4; // yay sertliği (1/sn), iç adım (ms)
export class Bakis {
  constructor() { this.s = []; this.tb = null; this.q = 22; this.D = 42; this.ph = null; this.k = [0, 0]; this.p = null; this.v = [0, 0]; }
  hiz(i) { const s = this.s, n = s[s.length - 1]; let j = s.length - 1; while (j > 0 && n.t - s[j - 1].t < 62) j--; const dt = n.t - s[j].t; return dt < 9 ? 0 : kis((n.c[i] - s[j].c[i]) / dt, -.014, .014); }
  hedef(t, i) { const s = this.s, n = s[s.length - 1]; if (t >= n.t) { if (!n.d) return n.c[i]; const u = t - n.t; return n.c[i] + this.hiz(i) * (u < 90 ? u : 90 + 75 * (1 - Math.exp(-(u - 90) / 75))); } let j = s.length - 2; while (j >= 0 && s[j].t > t) j--; if (j < 0) return s[0].c[i]; const a = s[j], b = s[j + 1]; return a.c[i] + (b.c[i] - a.c[i]) * (t - a.t) / (b.t - a.t); }
  // t: telefonun saati, d: parmak ekranda mı, simdi: ekranın saati (ms)
  ekle(t, x, y, d, simdi) { const s = this.s, n = s[s.length - 1], c = [x, y]; if (n) { const sifir = Math.abs(x - n.c[0]) > 2.5 || Math.abs(y - n.c[1]) > 2.5 || t < n.t - 1500; if (sifir) { const f = [x - n.c[0], y - n.c[1]]; for (const q of s) { q.c[0] += f[0]; q.c[1] += f[1]; } if (this.p) { this.p[0] += f[0]; this.p[1] += f[1]; } if (t <= n.t) { s.length = 0; this.tb = null; this.ph = null; } } else if (t <= n.t) { if (t === n.t) n.d = d; return; } }
    const g = simdi - t; if (this.tb === null || g < this.tb) this.tb = g; else this.tb += Math.min(60, g - this.tb) * .0015; const L = Math.min(200, g - this.tb); this.q = kis(this.q + (L > this.q ? 1.5 : -.26), 0, 90);
    const m = s[s.length - 1], uz = m && this.ph !== null && this.ph > m.t ? [this.hedef(this.ph, 0), this.hedef(this.ph, 1)] : null; if (m && !m.d && t - m.t > 120) s.push({ t: t - 20, c: m.c.slice(), d: 0 }); s.push({ t, c, d });
    if (uz) for (let i = 0; i < 2; i++) this.k[i] += uz[i] - this.hedef(this.ph, i); // ileri tahmin ile gerçek arasındaki fark, sonra erir
    while (s.length > 3 && s[1].t < Math.min(this.ph ?? t, t - 140)) s.shift(); if (s.length > 200) s.splice(0, 100); }
  // ms: bu karenin süresi. Kameraya eklenecek açı farkını verir
  adim(ms, simdi) { const c = [0, 0]; if (!this.s.length) return c; const Dh = kis(this.q + 20, 30, 105); this.D += kis(Dh - this.D, -.04 * ms, .07 * ms); const son = simdi - this.tb - this.D; if (this.ph === null || Math.abs(son - this.ph - ms) > 400) { this.ph = son - ms; } if (!this.p) this.p = [this.hedef(this.ph, 0), this.hedef(this.ph, 1)];
    const p0 = [...this.p], uc = this.ph + ms + (son - this.ph - ms) * (1 - Math.exp(-ms / 250)), n = Math.max(1, Math.ceil(ms / ADIM)), h = ms / n / 1000, er = Math.exp(-h / .11), e = Math.exp(-YAY * h); for (let j = 0; j < n; j++) { const a = this.ph + (uc - this.ph) * j / n, b = this.ph + (uc - this.ph) * (j + 1) / n; for (let i = 0; i < 2; i++) { const T0 = this.hedef(a, i) + this.k[i]; this.k[i] *= er; const T1 = this.hedef(b, i) + this.k[i], V = (T1 - T0) / h, f = this.p[i] - T0, w = this.v[i] - V + YAY * f; this.p[i] = T1 + (f + w * h) * e; this.v[i] = V + (w - YAY * (f + w * h)) * e; if (Math.abs(this.p[i] - T1) < 1e-5 && Math.abs(this.v[i]) < 1e-3 && Math.abs(this.k[i]) < 1e-5) { this.p[i] = T1; this.v[i] = 0; this.k[i] = 0; } } }
    this.ph = uc; for (let i = 0; i < 2; i++) c[i] = this.p[i] - p0[i]; return c; }
}
