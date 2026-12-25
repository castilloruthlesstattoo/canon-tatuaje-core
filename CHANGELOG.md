# Historial de cambios

Nada se borra: las versiones anteriores siguen en el historial de este repositorio.

## 2.3.0 · 25-12-2026
**Corrige** lo que encontró la auditoría a ciegas de la 2.2.0, que le puso un 6,5.
- **Un motivo inventado, retirado.** El canon decía que el concurso de Bruselas de 1998 hablaba de «ornamental» por respeto a las tradiciones vivas. La fuente solo dice que era para evitar confusión.
- **Quién habla.** La mención de *Old English* de 1998 es de Mike Malone, de China Sea Tattoo (Honolulu). El artículo de 1986 sobre *blackwork* lo firma Tattoo Bob; «Power» venía del nombre de su empresa. El perfil de 2001 es de Frank Flores.
- **Blackwork, mejor contado.** El uso de 1986 se repite en 1988 y 1989, pero quien lo define es parte interesada, y liga el estilo a la cárcel un solo artículo. El cambio de sentido no fue limpio: en 2011 un glosario aún le daba el antiguo.
- **Una fecha.** La convención de San José es de octubre de 2009, no de 2010.
- **Neotradicional.** La palabra sale ya en 2002, para tatuaje de Nueva Zelanda. En su sentido de hoy, lo más antiguo leído sigue siendo diciembre de 2008.
- **El recuento.** Un número de revista estaba dos veces y había un falso positivo: son 168 números, no 169. Se añaden sus límites.
- **Marcas que bajan.** Los concursos con premio de realismo, de ✅ a 📰. Varias afirmaciones que juntaban voces distintas se parten y quedan en ⚠️.
- **Recuerdos, como recuerdos.** Lo que cuenta el director de *International Tattoo Art* lo escribe de memoria en 2011, y ahora se dice.

**Añade** pruebas de 1992 a 2001, los años que faltaban. Salen de cinco documentos con fecha de `rec.arts.bodyart`, un foro público de aficionados, y pasaron su propia auditoría a ciegas antes de publicarse: un 7, con las correcciones ya aplicadas.
- **Blackwork:** en julio de 2000, la lista de tatuadores del foro lo junta con «tribal», también para Leo Zulueta. Una de esas reseñas lleva fecha de agosto de 1993, que no se ha podido confirmar.
- **Realismo:** hay premios aparte para retrato y realismo desde 1994, no desde 1997.
- **Tradicional:** en 1994 se anuncia un seminario de «Traditional Flash Painting», de Mike Malone.
- **Acuarela:** en 1994 el foro ve algo «watercolor-like» en Kari Barba. Es una comparación, no el nombre del estilo.
- **New School:** no aparece en el foro ni en 1994, ni en 1995, ni en 2000. Sí se habla de grafiti.
- **`NOMBRES.md`:** ocho concursos leídos de 1994 a 2002.

**Añade también** pruebas de fuera del oficio, de 1980 a 1998: un documental, revistas de arte y de museo, prensa y trabajos académicos. En su primera auditoría a ciegas sacaron un 5,5; corregidas, un 8.
- **Tradicional:** «old school» consta en 1980, como tarde, y no en 1989. Está en el rótulo de Stoney St. Clair y en boca de Ed Hardy, en el documental *Stoney Knows How*. En 1988, el historiador del arte Arnold Rubin habla de «international folk style». El sombreado deja de ser «escaso»: tres voces lo dan por cargado y una dice que lleva poco. Y un antropólogo explica en 1994, en la revista de un museo, por qué el contorno es macizo.
- **Acuarela:** en 1981, *Artforum* describe tatuaje de tonos suaves sin línea que los encierre, de Jamie Summers. Es anterior en casi treinta años a la fecha que se suele dar. Solo se ha leído un extracto y faltan fotos.
- **Blackwork:** entra Thom DeVita, que tatuaba en Nueva York cuando era ilegal; *The New York Times* lo da por quizá el primer estadounidense en lo «tribal». Y «neo-tribal» circula ya en los 80, dentro y fuera del oficio.
- **Fine Line:** una revista académica lo define en 1998 por usar una aguja en lugar de tres.

## 2.2.0 · 25-12-2026
- **Los nombres, con fecha.** Se han leído revistas de tatuaje escaneadas de 1986 a 2016 y extractos de libros. Con eso baja la fecha más antigua leída de seis nombres: *ornamental* (de 2019 a 1998), *illustrative* (de 2016 a 2007), *new school* (de 2006 a 1997), *neo-traditional* (de 2011 a 2008), *Old English* en el tatuaje (de 2002 a 1998) y *blackwork* (de 2009 a 1986).
- **Blackwork ha cambiado de sentido.** En 1986 nombraba el negro y gris de cárcel, de aguja única. En 2002 ya va aparte del *black and gray*.
- **Realismo:** que el retrato y el fotorrealismo salen del negro y gris de cárcel pasa de ⚠️ a ✅. **Tradicional:** su vuelta en los 90, de ⚠️ a ✅. **Acuarela:** su auge de 2010 a 2015, de ⚠️ a ✅.
- **`NOMBRES.md`:** once listas, desde cuándo consta cada nombre, cuáles han cambiado de sentido, qué premiaban los concursos y en cuántos de 169 números de revista sale cada uno.
- **`datos/corpus-revistas.json` y `herramientas/corpus_revistas.py`:** la medición, para repetirla. No incluye el texto de las revistas.
- **Piel y oficio, v2:** un caso contado de cómo envejece un tatuaje de hacia 1971.
- **`REVISION-EXTERNA.md`:** guía y preguntas para quien quiera revisar el canon desde fuera.
- **Por estilo, en `canon-resumido.json`:** `desde_cuando`.

## 2.1.0 · 25-12-2026
- **Ficha base nueva, *Del encargo a la piel*:** cómo se trabaja una pieza, del primer mensaje al retoque. Encargo, diseño, calco, día de la cita, orden, sesiones, foto y tapados, y una tabla con lo que cambia en cada estilo. Se apoya en el examen oficial de Austria para tatuar y en la ley española. En los datos, `base_proceso`.
- **`NOMBRES.md`:** qué nombre usan diez listas publicadas entre 1997 y 2026, y a qué ficha va cada nombre. Explica por qué no hay ficha de «tribal». En los datos, `indice_de_nombres` y `datos/nombres.json`.
- **Por estilo:** `en_la_mesa` y `presencia_en_listas`.
- **Cremas anestésicas:** aviso con lo que dicen la AEMPS y la FDA.
- **Política `lecturas_policiales_chicanas`:** deja de reproducir las equivalencias que prohíbe usar.

## 2.0.0 · 25-12-2026
- **Modelo nuevo.** Cada frase comprobable tiene identificador, fuentes, localizador y nivel de lectura. La marca la calcula un programa, no quien escribe.
- **Estilos nuevos:** Realismo, New School, Acuarela, Trash Polka, Biomecánico, Cyber sigilism, Ignorant e Ilustrativo.
- **Las ocho fichas anteriores** pasan al modelo nuevo y se corrigen.
- **Ficha base nueva, *Piel y oficio*:** lo que vale para cualquier estilo. Piel, envejecimiento, zonas, piel oscura, salud, higiene, curación, tintas y ley en España, con avisos para las apps (`base_comun` en los datos).
- **Dos auditorías a ciegas por estilo**, hechas por sistemas de IA que no vieron la redacción: media de 7,3 antes de corregir y de 8,0 después. Las correcciones pedidas están aplicadas; la objeción que queda en cada ficha está en `AUDITORIA.md`.
- **Hallazgos con fecha:** el nombre «Trash Polka» en abril de 2010; la etiqueta #cybersigilism en noviembre de 2021; piezas biomecánicas de hacia 1991 a 1994; el precedente del *kolam* en 1901 y 1937; letra gótica en una tela de flash de Copenhague de hacia 1938.
- **Perfil visual de diez ejes**, con la deformación como eje propio.
- **Mediciones repetidas** con un programa publicado y probado. El negro del flash tradicional baja: antes 14–16 %, ahora medianas del 9 al 13 % según la mano, con media de 10,5 (101 diseños, cinco manos). El método anterior contaba como negro los azules y verdes oscuros. Se retira el negro del japonés como cifra de estilo: cambia demasiado de un grabador a otro.
- **Fuera las claves de lectura** de lágrimas y puntos en Chicano: el canon dice que circulan sin código verificado y no las reproduce.
- Entran `datos/`, `fichas/`, `herramientas/`, `medicion/`, `registros/`, `esquema/`, la política editorial, la auditoría y la plantilla para proponer cambios.
- `canon-resumido.json` conserva las claves del 23-12-2026 y añade otras. En Blackwork, `rasgos_habituales` pasa de objeto a lista; en `numeros`, la rama va en `ambito`.

## 23-12-2026
- Ocho fichas revisadas tras auditoría. Normas orientativas y políticas con `accion`.

## 12-12-2026
- Primera publicación, con ocho estilos.
