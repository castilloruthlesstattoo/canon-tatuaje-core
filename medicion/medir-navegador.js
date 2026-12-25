/* CANON-TATUAJE-CORE · medición de imágenes de museo en el navegador
   Se pega en la consola de una pestaña de commons.wikimedia.org. No descarga ni guarda imágenes: las lee en memoria.
   Versión 2 · 25-12-2026 · Mediciones propias de Ruthless 📏, sin revisión externa. Ver LEEME.md. */

// Carga una lámina de Commons por su título, a un ancho pedido (el servidor elige el tamaño más próximo).
const api = async u => (await fetch('/w/api.php?format=json&action=query&origin=*&' + u)).json();
async function cargar(titulo, ancho = 1200) {
  const r = await api('prop=imageinfo&iiprop=url|size&iiurlwidth=' + ancho + '&titles=' + encodeURIComponent('File:' + titulo));
  const i = Object.values(r.query.pages)[0].imageinfo[0];
  return createImageBitmap(await (await fetch(i.thumburl || i.url)).blob());
}

/* A) NEGRO Y COLOR EN UNA ZONA
   c = recorte [x0,y0,x1,y1] en fracción de la imagen; polys = polígonos en fracción del recorte; q = percentil de la piel de referencia.
   Piel de referencia: percentil 90 de cada canal dentro de la zona (la piel o el papel más claros, sin contar brillos).
   negroNN: píxeles cuyo canal más alto no llega al NN % de esa referencia. tinta: algún canal por debajo del 80 %.
   rojo: el rojo supera en 0,2 a los otros dos. azul: el azul supera al rojo en 0,1. Rojo y azul no cuentan lo ya contado como negro40. */
function zonas(bm, c, polys, q = .9) {
  const X0 = Math.round(c[0] * bm.width), Y0 = Math.round(c[1] * bm.height), W = Math.round((c[2] - c[0]) * bm.width), H = Math.round((c[3] - c[1]) * bm.height);
  const x = new OffscreenCanvas(W, H).getContext('2d', { willReadFrequently: true }); x.drawImage(bm, X0, Y0, W, H, 0, 0, W, H);
  const d = x.getImageData(0, 0, W, H).data;
  const y = new OffscreenCanvas(W, H).getContext('2d', { willReadFrequently: true }); y.fillStyle = '#fff';
  for (const p of polys) { y.beginPath(); p.forEach(([a, b], i) => i ? y.lineTo(a * W, b * H) : y.moveTo(a * W, b * H)); y.closePath(); y.fill(); }
  const M = y.getImageData(0, 0, W, H).data, ix = [];
  for (let i = 0; i < W * H; i++) if (M[4 * i + 3] > 127) ix.push(4 * i);
  const pc = o => { const a = Uint8Array.from(ix, i => d[i + o]).sort(); return a[Math.floor((a.length - 1) * q)]; };
  const R = [pc(0), pc(1), pc(2)], n = ix.length, s = { negro30: 0, negro40: 0, negro50: 0, tinta: 0, rojo: 0, azul: 0 };
  for (const i of ix) {
    const r = d[i] / R[0], g = d[i + 1] / R[1], b = d[i + 2] / R[2], mx = Math.max(r, g, b), mn = Math.min(r, g, b);
    if (mx < .3) s.negro30++; if (mx < .4) s.negro40++; if (mx < .5) s.negro50++; if (mn < .8) s.tinta++;
    if (mx >= .4) { if (r - Math.max(g, b) > .2) s.rojo++; else if (b - r > .1) s.azul++; }
  }
  const o = { n, ref: R }; for (const k in s) o[k] = +(100 * s[k] / n).toFixed(1); return o;
}

/* B) PESO DE LA LETRA (grosor del trazo vertical / altura de la x)
   x0..y1 = bloque de texto en fracción de la imagen; segs = tramos verticales en que se parte cada línea.
   1) Umbral a medio camino entre papel (percentil 85) y tinta (percentil 4); la tinta roja se descarta.
   2) La banda de altura x son las filas con más del 38 % del máximo de tinta por fila.
   3) El trazo es la mediana de los tramos negros en el 32–68 % central de la banda. Se dan mediana y cuartiles por tramo. */
function letra(bm, x0, y0, x1, y1, segs = 3) {
  const W = Math.round((x1 - x0) * bm.width), H = Math.round((y1 - y0) * bm.height);
  const x = new OffscreenCanvas(W, H).getContext('2d', { willReadFrequently: true });
  x.drawImage(bm, Math.round(x0 * bm.width), Math.round(y0 * bm.height), W, H, 0, 0, W, H);
  const d = x.getImageData(0, 0, W, H).data, L = new Float32Array(W * H);
  for (let i = 0; i < W * H; i++) L[i] = .299 * d[4 * i] + .587 * d[4 * i + 1] + .114 * d[4 * i + 2];
  const res = [], sw = Math.floor(W / segs), md = a => { a.sort((p, q) => p - q); return a.length ? a[a.length >> 1] : 0; };
  for (let s = 0; s < segs; s++) {
    const X0 = s * sw, v = []; for (let y = 0; y < H; y += 2) for (let q = X0; q < X0 + sw; q += 2) v.push(L[y * W + q]);
    v.sort((a, b) => a - b); const th = (v[Math.floor(v.length * .85)] + v[Math.floor(v.length * .04)]) / 2;
    const b = new Uint8Array(sw * H), prof = new Float32Array(H);
    for (let y = 0; y < H; y++) { let n = 0; for (let q = 0; q < sw; q++) { const i = y * W + X0 + q, on = L[i] < th && !(d[4 * i] > 1.6 * d[4 * i + 1]) ? 1 : 0; b[y * sw + q] = on; n += on; } prof[y] = n / sw; }
    const p95 = [...prof].sort((a, c) => a - c)[Math.floor(H * .95)], T = .38 * p95; let y = 0;
    while (y < H) { if (prof[y] > T) { let e = y; while (e < H && (prof[e] > T || prof[Math.min(H - 1, e + 2)] > T || prof[Math.min(H - 1, e + 4)] > T)) e++; const h = e - y; if (y > 2 && e < H - 3 && h > 10) res.push({ s, y0: y, y1: e, h }); y = e; } else y++; }
    for (const r of res.filter(r => r.s === s)) {
      const runs = [], gaps = [];
      for (let yy = Math.round(r.y0 + .32 * r.h); yy < Math.round(r.y0 + .68 * r.h); yy++) { let q = 0; while (q < sw) { const v0 = b[yy * sw + q]; let e = q; while (e < sw && b[yy * sw + e] === v0) e++; const l = e - q; if (q > 0 && e < sw) { if (v0) { if (l >= 2 && l < r.h * .6) runs.push(l); } else if (l < r.h * .8) gaps.push(l); } q = e; } }
      r.stem = md(runs); r.gap = md(gaps); r.nr = runs.length;
      let on = 0; for (let yy = r.y0; yy < r.y1; yy++) for (let q = 0; q < sw; q++) on += b[yy * sw + q];
      r.dens = 100 * on / (sw * r.h); r.ratio = r.stem / r.h;
    }
  }
  const mh = md(res.map(r => r.h)), ok = res.filter(r => r.nr > 40 && Math.abs(r.h - mh) < .25 * mh);
  const Q = (f, p) => { const v = ok.map(f).sort((a, b) => a - b); return v.length ? v[Math.floor((v.length - 1) * p)] : 0; }, m = f => md(ok.map(f));
  return { tramos: ok.length, altura_x_px: m(r => r.h), trazo_px: m(r => r.stem), trazo_sobre_x: +m(r => r.ratio).toFixed(3), q1: +Q(r => r.ratio, .25).toFixed(3), q3: +Q(r => r.ratio, .75).toFixed(3), hueco_sobre_trazo: +(m(r => r.gap) / m(r => r.stem)).toFixed(2), densidad_pct: +m(r => r.dens).toFixed(1) };
}
