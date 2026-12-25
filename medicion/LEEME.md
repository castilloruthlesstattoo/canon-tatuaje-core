# Medición de láminas de museo

- `PROTOCOLO.md`: qué se mide, resultados y límites. Empieza por aquí.
- `medidor.js`: el programa (Node o consola del navegador).
- `medir-navegador.js`: cobertura de tinta en estampas y peso de letra.
- `zonas-flash.json`, `zonas-kuniyoshi.json`, `zonas-kabuki.json`, `zonas-fotos-control.json`: láminas y zonas medidas.
- `resultados/`: una fila por diseño.

**Para repetirlo en el navegador:** abre la lámina en la web del museo, carga `medidor.js` en la consola y usa `Medidor.disenos` → `Medidor.recortar` → `Medidor.medir` y `Medidor.contorno`. Ninguna imagen se descarga ni se publica.
