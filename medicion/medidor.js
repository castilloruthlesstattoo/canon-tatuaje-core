/* CANON-TATUAJE-CORE · Medidor de láminas, versión 3.4 (25-12-2026). Funciona igual en Node y en la consola del navegador.
   Mide diseños sobre papel (flash, estampa, lámina). No sirve para fotos de piel. Definiciones en PROTOCOLO.md. */
(function (raiz) {
  // ---------- piezas básicas ----------
  // Distancia euclídea exacta de cada píxel de la máscara al borde (Felzenszwalb y Huttenlocher).
  function dt(m, W, H) {
    const INF = 1e12, n = Math.max(W, H), f = new Float64Array(n), d = new Float64Array(n), v = new Int32Array(n), z = new Float64Array(n + 1), g = new Float64Array(W * H);
    const una = L => { let k = 0; v[0] = 0; z[0] = -INF; z[1] = INF;
      for (let q = 1; q < L; q++) { let s; do { const r = v[k]; s = (f[q] + q * q - f[r] - r * r) / (2 * q - 2 * r); } while (s <= z[k] && --k > -1); k++; v[k] = q; z[k] = s; z[k + 1] = INF; }
      k = 0; for (let q = 0; q < L; q++) { while (z[k + 1] < q) k++; const r = v[k]; d[q] = (q - r) * (q - r) + f[r]; } };
    for (let x = 0; x < W; x++) { for (let y = 0; y < H; y++) f[y] = m[y * W + x] ? INF : 0; una(H); for (let y = 0; y < H; y++) g[y * W + x] = d[y]; }
    for (let y = 0; y < H; y++) { for (let x = 0; x < W; x++) f[x] = g[y * W + x]; una(W); for (let x = 0; x < W; x++) g[y * W + x] = d[x]; }
    const o = new Float32Array(W * H); for (let i = 0; i < o.length; i++) o[i] = Math.sqrt(Math.min(g[i], INF)); return o;
  }
  const no = m => m.map(v => v ? 0 : 1);
  function dilatar(m, W, H, r) { const d = dt(no(m), W, H), o = new Uint8Array(m.length); for (let i = 0; i < o.length; i++) o[i] = d[i] <= r ? 1 : 0; return o; }
  function erosionar(m, W, H, r) { const d = dt(m, W, H), o = new Uint8Array(m.length); for (let i = 0; i < o.length; i++) o[i] = d[i] > r ? 1 : 0; return o; }
  function abrir(m, W, H, r) { const e = erosionar(m, W, H, r); if (!e.some(v => v)) return new Uint8Array(m.length); const a = dilatar(e, W, H, r); for (let i = 0; i < a.length; i++) a[i] &= m[i]; return a; }
  // Esqueleto de Zhang y Suen (1984).
  function esqueleto(m0, W, H) {
    const m = Uint8Array.from(m0); for (let x = 0; x < W; x++) m[x] = m[(H - 1) * W + x] = 0; for (let y = 0; y < H; y++) m[y * W] = m[y * W + W - 1] = 0;
    let act = []; for (let i = 0; i < m.length; i++) if (m[i]) act.push(i);
    for (let cambio = true; cambio;) { cambio = false;
      for (let paso = 0; paso < 2; paso++) { const q = [];
        for (const i of act) { if (!m[i]) continue; const a = m[i - W], b = m[i - W + 1], c = m[i + 1], d = m[i + W + 1], e = m[i + W], f = m[i + W - 1], g = m[i - 1], h = m[i - W - 1], B = a + b + c + d + e + f + g + h; if (B < 2 || B > 6) continue;
          const A = (!a && b) + (!b && c) + (!c && d) + (!d && e) + (!e && f) + (!f && g) + (!g && h) + (!h && a); if (A !== 1) continue;
          if (paso === 0 ? (a * c * e === 0 && c * e * g === 0) : (a * c * g === 0 && a * e * g === 0)) q.push(i); }
        if (q.length) { cambio = true; for (const i of q) m[i] = 0; } }
      act = act.filter(i => m[i]); }
    return m;
  }
  const cuantil = (a, p) => { const s = Float32Array.from(a).sort(), k = (s.length - 1) * p, i = Math.floor(k); return s.length ? s[i] + (s[Math.min(i + 1, s.length - 1)] - s[i]) * (k - i) : NaN; };
  // sRGB relativo al papel → CIELAB (D65)
  const lin = v => v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4, ff = t => t > .008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116;
  const LUT = Float64Array.from({ length: 4097 }, (_, i) => lin(i / 4096));
  function lab(r, g, b) { const R = LUT[Math.round(r * 4096)], G = LUT[Math.round(g * 4096)], B = LUT[Math.round(b * 4096)];
    const X = ff((.412453 * R + .357580 * G + .180423 * B) / .950456), Y0 = .212671 * R + .715160 * G + .072169 * B, Y = ff(Y0), Z = ff((.019334 * R + .119193 * G + .950227 * B) / 1.088754);
    return [Y0 > .008856 ? 116 * Math.cbrt(Y0) - 16 : 903.3 * Y0, 500 * (X - Y), 200 * (Y - Z)]; }
  function ampliar(a, W, H, f) { // interpolación cúbica separable
    if (f === 1) return a; const c = t => { t = Math.abs(t); return t <= 1 ? 1.25 * t ** 3 - 2.25 * t * t + 1 : t < 2 ? -.75 * (t ** 3 - 5 * t * t + 8 * t - 4) : 0; };
    const eje = (L) => { const o = []; for (let i = 0; i < L * f; i++) { const p = (i + .5) / f - .5, k = Math.floor(p), w = [], q = []; for (let j = -1; j < 3; j++) { w.push(c(p - k - j)); q.push(Math.min(L - 1, Math.max(0, k + j))); } o.push([q, w]); } return o; };
    const ex = eje(W), ey = eje(H), t = new Float32Array(W * f * H), o = new Float32Array(W * f * H * f);
    for (let y = 0; y < H; y++) for (let x = 0; x < W * f; x++) { const [q, w] = ex[x]; t[y * W * f + x] = a[y * W + q[0]] * w[0] + a[y * W + q[1]] * w[1] + a[y * W + q[2]] * w[2] + a[y * W + q[3]] * w[3]; }
    for (let y = 0; y < H * f; y++) { const [q, w] = ey[y]; for (let x = 0; x < W * f; x++) o[y * W * f + x] = t[q[0] * W * f + x] * w[0] + t[q[1] * W * f + x] * w[1] + t[q[2] * W * f + x] * w[2] + t[q[3] * W * f + x] * w[3]; }
    return o;
  }
  // ---------- tintas efectivas ----------
  function tintas(h, total, pmin = .03) { const H = new Float64Array(36); for (const a of h) H[Math.floor((((a % 360) + 360) % 360) / 10) % 36] += 1 / total;
    const s = H.map((_, i) => [1, 2, 3, 2, 1].reduce((t, c, j) => t + c * H[(i - (j - 2) + 36) % 36], 0) / 9), pk = []; for (let i = 0; i < 36; i++) if (s[i] > 0 && s[i] >= s[(i + 35) % 36] && s[i] > s[(i + 1) % 36]) pk.push(i);
    const p = pk.map(() => 0); for (let i = 0; i < 36; i++) if (pk.length) { let mj = 0, md = 99; pk.forEach((j, k) => { const e = Math.min((i - j + 36) % 36, (j - i + 36) % 36); if (e < md) { md = e; mj = k; } }); p[mj] += H[i]; }
    let q = [1 - H.reduce((a, b) => a + b, 0), ...p].filter(v => v >= pmin); const t = q.reduce((a, b) => a + b, 0); q = q.map(v => v / t); return Math.exp(-q.reduce((a, v) => a + v * Math.log(v), 0)); }
  // ---------- simetría axial ----------
  function simetria(T, S, W, H, N = 96) {
    let a = H, b = 0, c = W, d = 0; for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (S[y * W + x]) { a = Math.min(a, y); b = Math.max(b, y + 1); c = Math.min(c, x); d = Math.max(d, x + 1); }
    const L = Math.max(b - a, d - c), oy = (L - (b - a)) >> 1, ox = (L - (d - c)) >> 1;
    const cuad = m => { const o = new Float64Array(N * N), n = new Float64Array(N * N); for (let y = 0; y < L; y++) for (let x = 0; x < L; x++) { const i = Math.floor(y * N / L) * N + Math.floor(x * N / L); n[i]++; const yy = y - oy + a, xx = x - ox + c; if (yy >= a && yy < b && xx >= c && xx < d && m[yy * W + xx]) o[i]++; } return o.map((v, i) => v / n[i]); };
    const G = [.054, .242, .4, .242, .054].map(v => v / .992), blur = q => { const t = new Float64Array(N * N), o = new Float64Array(N * N), cl = v => Math.min(N - 1, Math.max(0, v)); for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) for (let k = -2; k < 3; k++) t[y * N + x] += G[k + 2] * q[y * N + cl(x + k)]; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) for (let k = -2; k < 3; k++) o[y * N + x] += G[k + 2] * t[cl(y + k) * N + x]; return o; };
    const q = blur(cuad(T)), s = cuad(S), rot = (m, g) => { const o = new Float64Array(N * N), co = Math.cos(g * Math.PI / 180), si = Math.sin(g * Math.PI / 180), k = N / 2 - .5; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const u = co * (x - k) - si * (y - k) + k, v = si * (x - k) + co * (y - k) + k, i = Math.floor(u), j = Math.floor(v), fu = u - i, fv = v - j, P = (yy, xx) => yy < 0 || xx < 0 || yy >= N || xx >= N ? 0 : m[yy * N + xx]; o[y * N + x] = (1 - fv) * ((1 - fu) * P(j, i) + fu * P(j, i + 1)) + fv * ((1 - fu) * P(j + 1, i) + fu * P(j + 1, i + 1)); } return o; };
    let mejor = -1; for (let g = -6; g <= 6; g += 2) { const z = rot(q, g), t = rot(s, g); for (let e = -4; e <= 4; e++) { const A = [], B = []; for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = y * N + ((x - e + N) % N), j = y * N + ((N - 1 - x - e + N) % N); if (t[i] > .9 && t[j] > .9) { A.push(z[i]); B.push(z[j]); } } if (A.length < 50) continue; const ma = A.reduce((p, v) => p + v, 0) / A.length, mb = B.reduce((p, v) => p + v, 0) / B.length; let sab = 0, saa = 0, sbb = 0; for (let i = 0; i < A.length; i++) { sab += (A[i] - ma) * (B[i] - mb); saa += (A[i] - ma) ** 2; sbb += (B[i] - mb) ** 2; } mejor = Math.max(mejor, sab / Math.sqrt(saa * sbb)); } }
    return mejor;
  }
  // ---------- las ocho métricas ----------
  // rgba: píxeles; S: silueta del diseño; papel: anillo limpio (máscaras 0/1); f: ampliación para el grosor; masa: diámetro del disco (fracción de √A);
  // mota: longitud mínima de un trazo para contarlo como línea (fracción de √A): deja fuera el grano del papel y el punteado de la sombra.
  function medir(rgba, W, H, S, papel, { f = 3, masa = .030, mota = .05 } = {}) {
    const n = W * H, Y = new Float32Array(n), pr = [], pg = [], pb = [], yp = [], ys = []; let A = 0;
    for (let i = 0; i < n; i++) { const r = rgba[4 * i], g = rgba[4 * i + 1], b = rgba[4 * i + 2]; Y[i] = .2126 * r + .7152 * g + .0722 * b; if (papel[i]) { pr.push(r); pg.push(g); pb.push(b); yp.push(Y[i]); } if (S[i]) { A++; ys.push(Y[i]); } }
    const P = [cuantil(pr, .5), cuantil(pg, .5), cuantil(pb, .5)], Yp = cuantil(yp, .5), Yi = cuantil(ys, .02), y1 = cuantil(ys, .01), u = Math.sqrt(A), T = new Uint8Array(n), tonos = []; const osc = [[], [], []]; for (let i = 0; i < n; i++) if (S[i] && Y[i] <= y1) for (let c = 0; c < 3; c++) osc[c].push(rgba[4 * i + c]); const Q = osc.map(o => cuantil(o, .5)); let k3 = 0, k4 = 0, k5 = 0, R = 0, nt = 0;
    for (let i = 0; i < n; i++) if (S[i]) { const q = [0, 1, 2].map(c => Math.min(1, rgba[4 * i + c] / P[c])), L = lab(q[0], q[1], q[2]), C = Math.hypot(L[1], L[2]), dE = Math.hypot(L[0] - 100, L[1], L[2]);
      // negro: oscuro y sin color. La neutralidad se juzga tras igualar papel y tinta (blanco = papel, negro = lo más oscuro del diseño),
      // porque en papel amarillento una línea negra fina se ve parda.
      const e = [0, 1, 2].map(c => Math.min(1, Math.max(0, (rgba[4 * i + c] - Q[c]) / Math.max(1, P[c] - Q[c])))), Le = lab(e[0], e[1], e[2]), neutro = Math.hypot(Le[1], Le[2]) < 20;
      if (neutro) { if (Y[i] < .3 * Yp) k3++; if (Y[i] < .4 * Yp) k4++; if (Y[i] < .5 * Yp) k5++; } if (dE < 10) R++; else { T[i] = 1; nt++; if (C >= 20 && !neutro) tonos.push(Math.atan2(L[2], L[1]) * 180 / Math.PI); } }
    const g = ampliar(Y, W, H, f), w = W * f, h = H * f, m = new Uint8Array(w * h), um = (Yp + Yi) / 2; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) if (S[Math.floor(y / f) * W + Math.floor(x / f)] && g[y * w + x] < um) m[y * w + x] = 1;
    const d = dt(m, w, h), k = esqueleto(m, w, h), M = abrir(m, w, h, masa * u * f / 2); let nm = 0, nM = 0; for (let i = 0; i < m.length; i++) { nm += m[i]; nM += M[i]; if (M[i]) k[i] = 0; }
    if (mota) { const min = mota * u * f, vis = new Uint8Array(k.length); for (let s0 = 0; s0 < k.length; s0++) if (k[s0] && !vis[s0]) { const q = [s0], c = [s0]; vis[s0] = 1; while (q.length) { const i = q.pop(); for (const j of [i - 1, i + 1, i - w, i + w, i - w - 1, i - w + 1, i + w - 1, i + w + 1]) if (j >= 0 && j < k.length && k[j] && !vis[j]) { vis[j] = 1; q.push(j); c.push(j); } } if (c.length < min) for (const i of c) k[i] = 0; } }
    let lar = 0; const gr = []; for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = y * w + x; if (!k[i]) continue; gr.push((2 * d[i] - 1) / f); if (x + 1 < w && k[i + 1]) lar++; if (y + 1 < h) { if (k[i + w]) lar++; if (x + 1 < w && k[i + w + 1]) lar += Math.SQRT2; if (x > 0 && k[i + w - 1]) lar += Math.SQRT2; } } lar /= f;
    const ok = lar >= u, q = ok ? [.15, .5, .85].map(p => cuantil(gr, p)) : [NaN, NaN, NaN], r2 = (v, e = 1) => Number.isFinite(v) ? +v.toFixed(e) : null;
    return { lado_px: Math.round(u), K30: r2(100 * k3 / A), K40: r2(100 * k4 / A), K50: r2(100 * k5 / A), R: r2(100 * R / A), w_px: r2(q[1], 2), w: r2(1000 * q[1] / u, 1), V: r2(q[2] / q[0], 2), F: r2(100 * nM / nm), D: r2(lar / u), Cr: r2(nt ? 100 * tonos.length / nt : 0), N: r2(tintas(tonos, nt || 1), 2), phi: r2(simetria(T, S, W, H), 2) };
  }
  // ---------- grosor del contorno exterior ----------
  // Desde cada píxel del borde de la silueta avanza hacia dentro por la normal y mide cuánto dura la tinta (umbral a medio camino entre papel y tinta).
  // Descarta los tramos más anchos que la masa (contorno pegado a una sombra) y los huecos sin tinta. Es la medida de línea que se usa en flash pintado,
  // donde el esqueleto se confunde con las pinceladas de la sombra.
  function contorno(rgba, W, H, S, papel, { masa = .030, paso = .25 } = {}) {
    const n = W * H, Y = new Float32Array(n), yp = [], ys = []; let A = 0; for (let i = 0; i < n; i++) { Y[i] = .2126 * rgba[4 * i] + .7152 * rgba[4 * i + 1] + .0722 * rgba[4 * i + 2]; if (papel[i]) yp.push(Y[i]); if (S[i]) { A++; ys.push(Y[i]); } }
    const um = (cuantil(yp, .5) + cuantil(ys, .02)) / 2, u = Math.sqrt(A), tope = masa * u, ds = dt(S, W, H), de = dt(no(S), W, H), s = new Float32Array(n); for (let i = 0; i < n; i++) s[i] = S[i] ? ds[i] : -de[i];
    const L = (x, y) => { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j; if (i < 0 || j < 0 || i > W - 2 || j > H - 2) return 255; const k = j * W + i; return (1 - b) * ((1 - a) * Y[k] + a * Y[k + 1]) + b * ((1 - a) * Y[k + W] + a * Y[k + W + 1]); };
    const g = []; let borde = 0; for (let y = 3; y < H - 3; y++) for (let x = 3; x < W - 3; x++) { const i = y * W + x; if (!S[i] || (S[i - 1] && S[i + 1] && S[i - W] && S[i + W])) continue; borde++; let gx = 0, gy = 0; for (let k = -2; k < 3; k++) { gx += s[i + k * W + 2] - s[i + k * W - 2]; gy += s[i + 2 * W + k] - s[i - 2 * W + k]; } const m = Math.hypot(gx, gy); if (m < 1e-3) continue; gx /= m; gy /= m;
      let t = -3, t0 = null; for (; t < .012 * u + 3; t += paso) if (L(x + gx * t, y + gy * t) < um) { t0 = t; break; } if (t0 === null) continue; let t1 = null; for (t = t0; t <= t0 + tope + 1; t += paso) if (L(x + gx * t, y + gy * t) >= um) { t1 = t; break; } if (t1 !== null && t1 - t0 <= tope) g.push(t1 - t0); }
    const q = [.15, .25, .5, .75, .85].map(p => +cuantil(g, p).toFixed(2)); return { px: q[2], px_q1: q[1], px_q3: q[3], mil: +(1000 * q[2] / u).toFixed(1), variacion: +(q[4] / Math.max(q[0], paso)).toFixed(2), tramos: g.length, valido_pct: +(100 * g.length / borde).toFixed(0), lado_px: Math.round(u) };
  }
  // ---------- silueta y papel automáticos en láminas de fondo limpio ----------
  // Devuelve los diseños de la lámina: componentes de tinta cerrados al «cierre» (fracción del lado) y rellenos hasta el borde exterior.
  function disenos(rgba, W, H, { cierre = .02, minimo = .01, dEmin = 10, margen = 0 } = {}) {
    const n = W * H, Y = new Float32Array(n), mu = []; for (let i = 0; i < n; i++) Y[i] = .2126 * rgba[4 * i] + .7152 * rgba[4 * i + 1] + .0722 * rgba[4 * i + 2]; for (let i = 0; i < n; i += 7) mu.push(Y[i]); const cl = cuantil(mu, .8);
    const pr = [], pg = [], pb = []; for (let i = 0; i < n; i += 5) if (Math.abs(Y[i] - cl) < 10) { pr.push(rgba[4 * i]); pg.push(rgba[4 * i + 1]); pb.push(rgba[4 * i + 2]); } const P = [pr, pg, pb].map(a => cuantil(a, .5));
    const t = new Uint8Array(n), mx = Math.round(margen * W), my = Math.round(margen * H); for (let y = my; y < H - my; y++) for (let x = mx; x < W - mx; x++) { const i = y * W + x, L = lab(Math.min(1, rgba[4 * i] / P[0]), Math.min(1, rgba[4 * i + 1] / P[1]), Math.min(1, rgba[4 * i + 2] / P[2])); if (Math.hypot(L[0] - 100, L[1], L[2]) >= dEmin * 1.5) t[i] = 1; }
    const lim = abrir(t, W, H, 1), r = cierre * Math.max(W, H) / 2, c = erosionar(dilatar(lim, W, H, r), W, H, r);
    const fuera = new Uint8Array(n), pila = []; for (let x = 0; x < W; x++) pila.push(x, (H - 1) * W + x); for (let y = 0; y < H; y++) pila.push(y * W, y * W + W - 1);
    while (pila.length) { const i = pila.pop(); if (fuera[i] || c[i]) continue; fuera[i] = 1; const x = i % W; if (x) pila.push(i - 1); if (x < W - 1) pila.push(i + 1); if (i >= W) pila.push(i - W); if (i < n - W) pila.push(i + W); }
    const et = new Int32Array(n), out = []; let e = 0; for (let s = 0; s < n; s++) if (!fuera[s] && !et[s]) { e++; const q = [s]; et[s] = e; let a = 0, x0 = W, x1 = 0, y0 = H, y1 = 0; while (q.length) { const i = q.pop(), x = i % W, y = (i - x) / W; a++; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; for (const j of [x ? i - 1 : -1, x < W - 1 ? i + 1 : -1, i - W, i + W]) if (j >= 0 && j < n && !fuera[j] && !et[j]) { et[j] = e; q.push(j); } } if (a >= minimo * n) out.push({ e, area: a, caja: [x0, y0, x1, y1] }); }
    return out.map(o => { const S = new Uint8Array(n); for (let i = 0; i < n; i++) S[i] = et[i] === o.e ? 1 : 0; const u = Math.sqrt(o.area), a = dilatar(S, W, H, .02 * u), b = dilatar(S, W, H, .09 * u), p = new Uint8Array(n); for (let i = 0; i < n; i++) p[i] = b[i] && !a[i] && fuera[i] && !t[i] ? 1 : 0; return { ...o, S, papel: p }; });
  }
  // Recorta la caja del diseño con margen, para medir solo ese trozo.
  function recortar(rgba, W, H, o, mg = .12) { const [x0, y0, x1, y1] = o.caja, g = Math.round(mg * Math.max(x1 - x0, y1 - y0)), a = Math.max(0, x0 - g), b = Math.max(0, y0 - g), c = Math.min(W, x1 + g + 1), d = Math.min(H, y1 + g + 1), w = c - a, h = d - b, r = new Uint8ClampedArray(4 * w * h), S = new Uint8Array(w * h), p = new Uint8Array(w * h);
    for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) { const i = (y + b) * W + x + a, j = y * w + x; for (let k = 0; k < 4; k++) r[4 * j + k] = rgba[4 * i + k]; S[j] = o.S[i]; p[j] = o.papel[i]; } return { rgba: r, W: w, H: h, S, papel: p }; }
  // ---------- dibujos de control de valor conocido (PROTOCOLO.md, tabla F) ----------
  function fantoma(q, borroso = 0) { const N = 600, c = 299.5, r = 240, o = new Uint8ClampedArray(4 * N * N), S = new Uint8Array(N * N), p = new Uint8Array(N * N), pone = (i, a) => { o[4 * i] = a[0]; o[4 * i + 1] = a[1]; o[4 * i + 2] = a[2]; o[4 * i + 3] = 255; }, ink = [28, 26, 26];
    for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) { const i = y * N + x, dx = x - c, dy = y - c, d = Math.hypot(dx, dy); let col = q === 'G' ? [245, 212, 128] : [238, 232, 215]; S[i] = d <= r ? 1 : 0; p[i] = d >= 1.05 * r && d <= 1.14 * r ? 1 : 0; let a = (Math.atan2(dy, dx) * 180 / Math.PI + 360) % 360;
      if (d <= r) { if (q === 'A' || q === 'G') { for (let k = -5; k <= 5; k++) { const bx = k * .16 * r; if (Math.abs(dx - bx) <= 3 && Math.abs(dy) <= Math.sqrt(Math.max(0, (.9 * r) ** 2 - bx * bx))) col = q === 'G' ? [36, 24, 4] : ink; } } if (q === 'B' && dx < 0) col = ink;
        if (q === 'C') { const s = Math.floor(a / 90), t = a % 90; if (t >= 2 && t <= 88) col = [ink, [176, 34, 36], [20, 84, 48], [225, 180, 40]][s]; } if (q === 'D') { for (let k = 0; k < 12; k++) { const g = k * 15 * Math.PI / 180; if (Math.abs(-Math.sin(g) * dx + Math.cos(g) * dy) <= 2) col = ink; } if (Math.abs(d - .6 * r) <= 2) col = ink; }
        if (q === 'E') for (let k = 1; k <= 4; k++) for (const s of [-1, 1]) if (Math.abs(dx - s * .18 * r * k) <= (k % 2 ? 1.5 : 4.5) && Math.abs(dy) <= .55 * r) col = ink; }
      if (q === 'F' && d <= r && (d >= r - 8 || (dx > 0 && dy > 0 && d > .5 * r))) col = ink; pone(i, col); } for (let v = 0; v < borroso; v++) for (const [ax, ay] of [[1, 0], [0, 1]]) { const t = Uint8ClampedArray.from(o); for (let y = 1; y < N - 1; y++) for (let x = 1; x < N - 1; x++) for (let c = 0; c < 3; c++) { const j = 4 * (y * N + x) + c, k = 4 * (ay * N + ax); o[j] = (t[j - k] + 2 * t[j] + t[j + k]) / 4; } } return { rgba: o, W: N, H: N, S, papel: p }; }
  const api = { medir, contorno, disenos, recortar, fantoma, dt, esqueleto, abrir, dilatar, erosionar, cuantil, version: '3.4' };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else raiz.Medidor = api;
})(typeof window !== 'undefined' ? window : globalThis);
