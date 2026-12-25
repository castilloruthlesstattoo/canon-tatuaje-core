# Historial de cambios

Nada se borra: las versiones anteriores siguen en el historial de este repositorio.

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
