# Protocolo de medición · versión 3.4 (25-12-2026)

Cómo mide el canon el negro, la línea, el color y la letra, qué vale cada número y qué no se puede decir con él. Mediciones propias de Ruthless 📏, sin revisión externa.

## 1. Regla de muestreo
- **Fuente** = una mano: un artista, un taller o, si es anónimo, un juego de láminas. Cuenta el número de manos, no el de diseños: diez diseños de la misma mano no son diez pruebas independientes.
- **Alcance:** menos de 5 manos, *caso de estudio*; de 5 a 9, *rango provisional*; 10 o más, con 30 diseños y fiabilidad comprobada, *rango publicable*. **Hoy, el negro del flash es rango provisional; todo lo demás, caso de estudio.**
- **Un soporte por cifra:** papel, estampa y piel no se mezclan. Las fotos antiguas no sirven: cuatro copias del mismo negativo dan 32 %, 11 %, 6 % y 0,3 % de negro.
- Se mide lo que haya en la colección, no «lo más típico». Las exclusiones se escriben con su motivo.

## 2. Preparación
1. Imagen de museo o archivo, sin retocar. Al menos 1.000 píxeles en el lado mayor del diseño; con líneas de menos de 4 píxeles, el grosor no se mide. Con diseños de unos 120 a 150 píxeles se usa el umbral del 50 % en vez del 40 % (apartado 4).
2. **Silueta:** el dibujo, cerrado y relleno hasta el borde exterior del contorno. Se revisa a la vista, diseño por diseño.
3. **Papel:** mediana de cada canal en un anillo limpio alrededor. Todo se expresa respecto a ese papel.

## 3. Qué mide `medidor.js`

| Dato | Definición |
|---|---|
| Negro | % de la silueta con menos del 40 % de la luz del papel y sin color. Antes de juzgar el color se iguala el papel al blanco y la tinta más oscura al negro. Se dan también el 30 y el 50 % |
| Papel libre | % de la silueta casi igual que el papel |
| Contorno | Desde el borde de la silueta hacia dentro, cuánto dura la tinta: mediana, en píxeles, en milésimas de la raíz del área y, si se conoce el tamaño de la hoja, en milímetros |
| Línea interior y su variación | Mediana del doble de la distancia al borde sobre el esqueleto del trazo; variación = percentil 85 entre percentil 15. Solo en dibujos de línea limpia: la sombra a pincel la confunde |
| Masa | % de la tinta oscura que aguanta quitar todo lo más fino que 30 milésimas de la raíz del área |
| Tintas | Número efectivo de familias de color |
| Simetría | De −1 a 1 respecto a un eje vertical; por debajo de 0,65 no se afirma nada |

`medir-navegador.js` guarda las dos medidas aparte: **zonas** (cobertura de tinta y negro en estampas japonesas) y **letra** (grosor del asta entre altura de la x).

## 4. Pruebas del programa
Siete dibujos de valor conocido, limpios y desenfocados (`node` con `Medidor.fantoma`):

| Dibujo | Valor real | Resultado |
|---|---|---|
| 11 barras de 6 px | negro 12,7 %; línea 6 px | 12,7 %; 5,7 px |
| Las mismas, papel amarillo y tinta parda | igual | igual |
| Media silueta negra | 50 %; masa 100 % | 50 %; 99,8 % |
| Negro, rojo, verde y amarillo | negro 23,9 %; 4 tintas | 23,9 %; 4,0 |
| 12 radios de 4 px | línea 4 px; simetría 1 | 3,6 px; 1,0 |
| Barras de 3 y 9 px | variación 3 | 3,0 |
| Anillo de 8 px con sombra pegada | contorno 8 px | 8,0 px |

Con las imágenes algo borrosas, el negro de las líneas finas depende del umbral: 8 % al 30, 13 % al 40.

**Baja resolución.** Los diez diseños de Petersen, reducidos a 150 píxeles, pierden 2,9 puntos con el umbral del 40 %. Con el del 50 % quedan a +0,6 puntos de media de la medida completa, entre −1,7 y +3,2 (`resultados/calibracion-resolucion-2026-12-25.csv`).

## 5. Resultados

**Flash: 101 diseños de cinco manos** (`resultados/flash-v3.4-2026-12-25.csv` y `flash-holger-2026-12-25.csv`)

| Conjunto | Diseños | Negro, mediana (mitad central) | Contorno |
|---|---|---|---|
| Cuaderno anónimo, EE. UU., c. 1890 · Peabody Essex Museum | 16 | 10 % (9–13) | 6,7 milésimas |
| Seis hojas, s. XX · SAAM 1998.84.50 | 30 | 9 % (5–11) | 8,8 milésimas; 0,57 mm |
| Clark & Sellers, c. 1900–1945 · Met 46.24 | 11 | 13 % (6–16) | 5,9 milésimas; 0,42 mm |
| P. Petersen, Dinamarca · Sjöhistoriska museet | 10 | 10 % (5–12) | 6,6 milésimas |
| Holger Jürgens, Copenhague, c. 1938 · Norsk Maritimt Museum, umbral del 50 % | 34 | 11 % (6–15) | sin medir |

Media de las cinco medianas: 10,5 % de negro; intervalo del 95 %, de 8,7 a 12,4 (t, 4 grados de libertad). Diseño a diseño varía mucho: la mitad queda entre el 6 y el 14 %, y los extremos son 0,4 y 73. Fuera del cálculo: dos reversos a línea de Clark & Sellers.

**De qué es esta cifra.** Del flash que los museos tienen en línea. Dos de las cinco manos son danesas (44 diseños), dos son anónimas y no hay ninguna lámina de Coleman, Dietzel, Rogers, Grimm ni Collins.

**Estampas japonesas: 20 láminas de cuatro autores.** La tinta cubre entre el 62 y el 90 % de la zona tatuada (mediana, 75 %). El negro no es comparable entre autores.

**Letra:** Biblia de 42 líneas, asta de 1/4,8 de la altura de la x; Ratdolt, 1/4,6; *Theuerdank* de 1519, 1/5,3; Van de Velde, 1/6.

## 6. Lo que nunca se dice con estos números
1. Que un estilo «es» un tanto por ciento de negro: lo es la muestra.
2. Que un diseño pertenece a un estilo, a un autor o a una época.
3. Que un diseño de una IA es auténtico o correcto por cumplirlos.
4. Milímetros en piel, duración ni envejecimiento.
5. Comparaciones entre papel y piel, o con cifras de otro programa.

## 7. Lo que falta
- Más manos: con diez, el flash pasa a rango publicable. Hoy son cinco.
- Una segunda persona que trace siluetas y zonas sin ver las primeras.
- Piel: solo con fotos hechas con una misma luz, una carta de color y permiso.

**Origen del protocolo:** adaptación de la investigación del canon sobre visión artificial y medición de estilo (25-12-2026). Los umbrales (40 % de luz, color 20, masa 30 milésimas) son decisiones propias.
