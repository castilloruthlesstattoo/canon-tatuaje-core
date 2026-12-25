# Para las apps · versión 2.3.0 (25-12-2026)

> **La versión 2.0.0 conserva las claves de la del 23-12-2026 y añade otras.** Dos avisos si ya leías la anterior: en Blackwork, `rasgos_habituales` pasa de objeto a lista, como en los demás; y en `numeros` la rama ya no va en el nombre del parámetro (`porcentaje_negro_blackout`), sino en `ambito`. El resto está en el campo `esquema` del JSON.

**Qué lee cada app**
- `canon-resumido.json` → Tiny Ink e InkFlow. Su forma está descrita en `esquema/canon-resumido.schema.json`.
- `canon-completo.md` → TattooVault: las fichas completas con sus fuentes.
- `canon-academia.md` → Ruthless Academy: las mismas fichas, ordenadas para estudiar.
- `datos/` → el detalle de cada frase y de cada fuente, para quien quiera enseñarlo.

Las apps **solo leen**. Pueden proponer cambios; nunca escriben aquí.

**Dirección fija:** `https://raw.githubusercontent.com/castilloruthlesstattoo/canon-tatuaje-core/main/canon-resumido.json`. Guarda una copia en la app y compara `version` una vez al día.

**Normas que orientan.** `rasgos_habituales` y `senales_para_revisar` nunca sirven para rechazar un diseño.

**`politicas_globales`: lo único que se aplica como regla.** Cada una lleva su `accion`:
- `bloquear_generacion`: la app no genera la imagen y explica por qué.
- `pasar_a_persona`: no decide la app; lo revisa una persona del estudio.
- `avisar_cliente`: se informa y decide el cliente; no bloquea.
- `no_usar_como_significado`: no se ofrece esa lectura; el motivo no se bloquea.
- `orientar_tatuador`: consejo de oficio para quien tatúa; no se enseña al cliente como un problema.

Respeta el `alcance` de cada política. El veto de tradiciones indígenas, por ejemplo, es solo para generar imágenes: no filtra búsquedas, clases ni textos.

**Lo nuevo por estilo**
- `en_10_segundos`: qué es, cómo se reconoce, con qué se confunde y con qué hay que tener cuidado.
- `perfil_visual`: diez ejes de 0 a 4 para comparar estilos. `base` dice si sale de una fuente, de una medición o del taller. Sirve para ordenar y sugerir, no para aprobar.
- `relaciones`: con qué estilos se confunde, de cuáles viene, con cuáles comparte recursos.
- `cronologia`, `maestros`, `piezas_de_referencia`, `sensibilidad` y `vacios`.
- `af`: identificadores de las afirmaciones que respaldan cada dato.

**`base_comun`: lo que vale para todos los estilos.** Piel, envejecimiento, zonas, piel oscura, reacciones, curación, tintas y ley en España. Trae `avisos_para_apps`: cuándo saltar, qué decir y con qué `accion`. Ninguno bloquea. El color de la piel nunca es motivo para negar un diseño.

**`base_proceso`: cómo se trabaja una pieza.** Encargo, diseño, calco, día de la cita, orden, sesiones, foto y tapados. También trae `avisos_para_apps`: textos que el cliente debe leer y firmar, foto con permiso, tapados, cremas anestésicas y precio.

**`indice_de_nombres`: qué hacer con lo que escribe la gente.** Busca ahí «tribal», «dotwork», «anime» o «manga» antes de elegir un estilo. `clase` dice qué es (rama, técnica, tema, formato, tradición viva…), `va_a` da las fichas y `politica`, la norma que hay que aplicar. Si `va_a` está vacío, no hay ficha que ofrecer: enseña la `nota`.

**Por estilo, además:** `en_la_mesa` (qué se resuelve primero y qué vigilar) y `presencia_en_listas` (en cuántas de once listas publicadas aparece). `desde_cuando` da lo más antiguo leído de cada nombre; no es el origen, y así hay que decirlo.

**Lo nuevo en general:** `base_comun`, `base_proceso`, `indice_de_nombres`, `familias`, `clave_identificacion` (ocho preguntas para reconocer un estilo) y `regla_de_clasificacion`.

**Números.** Un mismo `parametro` puede repetirse con distinto `ambito`: vale solo para esa rama. `validado: true` solo si todas sus pruebas son ✅. `alcance` dice si una medición es un caso de estudio o un rango provisional. `"valor": null` significa que no hay valor: no lo rellenes ni lo estimes.

**Maestros.** Sus nombres son para contar historia. No van en prompts ni en búsquedas de «al estilo de».

**Avisos.** La información legal está a 25-12-2026 y no es asesoramiento legal. El canon no autoriza a reproducir diseños de artistas vivos ni obra protegida.
