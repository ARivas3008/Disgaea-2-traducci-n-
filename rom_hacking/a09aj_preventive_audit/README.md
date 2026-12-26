# A09AJ — auditoría preventiva de entidades y matices TALK (2026-12-26)

Avance de auditoría, **no parche nuevo ni certificación de juego**. Base acumulativa comprobada: ISO JP ULJS00183 + A09AJ. Rama de recuperación vigente: base-canonica-acumulativa-rc12f. No se cambia el maestro ni las texturas, ni se publican ROM, DLC o estados de juego.

## 1. Regresión de entidades

El antecedente A09AI/A09AJ documenta que una descripción de 66 bytes de la clase zombi hacía desaparecer la vista previa propia y de entidades vecinas; acortarla exclusivamente a 56 bytes restauraba las vistas en la prueba A/B histórica. En esta auditoría se reconstruyó A09AJ con el generador entregado, con SHA-256 idéntico al manifiesto y al xdelta recibido. No se repitió PPSSPP: no hay pantalla/Xvfb ni partida normal en este entorno. No se afirma haber fijado la capacidad exacta del búfer ni el tamaño máximo universal.

Se extrajo y descomprimió START_JP.LZS de la ISO original y A09AJ. La tabla charhelp.dat conserva 163 registros de 152 bytes, 3 campos de 50 bytes por registro, encabezado de 8 bytes, 489 campos (431 no vacíos, 58 vacíos). Se verificaron los terminadores y rellenos. 244 campos no vacíos llevan texto directo; 187 usan tokens ASCII decimales ~@NNNN@~ que referencian 166 ranuras únicas en el EBOOT ELF, banco 0x18F000, paso 112 bytes, tokens 33–198. Se resolvió cada referencia física. El caso zombi es registro 59, campo 2, offset nativo 0x2374, token 113, EBOOT 0x192170. El espacio físico de 112 bytes no prueba que el destino del motor acepte 112.

Resultados reales del inventario:
- 343 líneas <=56 bytes, 58 líneas 57–63, 6 líneas 64–65, 24 líneas >=66. El original JP usa como máximo 44 bytes.
- 88 referencias/67 registros de ayuda/76 ranuras únicas exceden el umbral provisional de cuarentena de 56 bytes (sin NUL), y 30 líneas/26 registros alcanzan 64 bytes. 24 líneas/21 registros alcanzan o superan los 66 del caso zombi. Máximo real: 88 bytes. Las cifras por registro de ayuda no equivalen a número de personajes jugables, ni demuestran desapariciones.
- Todos los 431 campos no vacíos fueron inspeccionados en la ISO real, incluidos los 187 tokens. La prueba negativa sintética de 66 bytes en el token 113 activa el bloqueo sin tocar la ISO. No se afirma que los candidatos causen todos el fallo; se debe probar el límite del consumidor.
- El control no reescribe ni trunca texto. Antes de distribuir una candidata acumulativa, ejecutar la auditoría y bloquear si falla. No aumentar el umbral a partir del tamaño de la ranura; confirmar capacidad del destino, terminación NUL y codificación con prueba A/B de frontera 56–67, navegación secuencial y repetida entre las clases vecinas, salida/entrada de Asamblea, creación y otras pantallas que consumen esta ayuda. Verificar arranque frío y partidas. Para variantes DLC, repetir con sus START realmente activos y los mismos tokens/punteros; no se analizaron los DLC ES actuales en esta sesión. No hay certificación dinámica ni corrección binaria global todavía.

```sh
python3 audit_charhelp.py JP.iso CANDIDATA.iso --csv inventario.csv --json resultado.json
```

Código de salida 1: hay riesgo por longitud; otros errores: estructura no reconocida. Una salida provisional estática satisfactoria no autoriza release sin pruebas dinámicas. El perfil del banco corresponde a A09AJ; si cambia, verificar el nuevo desplazamiento/rango y ejecutar con los parámetros explícitos. La prueba negativa bloquea si desaparece la referencia del zombi hasta adaptar el perfil con evidencia. Se incluyen inventario completo (offsets, byte lengths, token e identificadores de contenido, sin diálogos) y QA.

## 2. Auditoría de traducción pragmática TALK

Se recuperó el maestro canónico real, no una copia histórica: script/master/GAME_SCRIPT_MASTER.json (blob Git 8dcc32560219e8c4d3ff5291f1dcde363ea095e3, V91-P03). Su JP es 432745937bc609b6cb23f56b2adc2e2eda58ac2f; ES fuente V91-P03 es 3b5d31737f1eb0dda6c0c8e966b0dd888c729880. Se confirmó el hash del JSON local mediante git hash-object. El master anterior V90-P09 y la corrección de raya inicial RC06 quedan intactos. No se usó el inglés como intermediario.

El cribado reproducible recorre 1704/1704 registros editoriales (juego base y DLC), mediante familias de expresiones idiomáticas, sarcasmo, fórmulas de cortesía, reproche, amenazas, elogios dudosos, refranes, dobles sentidos y giros figurados. Resultado: 295 bloques, 391 intervenciones candidatas, 448 coincidencias de patrones, 104 formas superficiales distintas. La coincidencia de cantidad de segmentos permite alineación preliminar de 1627/1704 bloques y 372/391 candidatos; 19 candidatos requieren emparejamiento manual. **No son 448 errores ni 104 modismos distintos demostrados:** hay polisemia, repeticiones, variantes, interjecciones y falsos positivos. No se afirma una lectura manual completa de los 1704 bloques.

Revisión contextual inicial: 29 intervenciones: 3 correcciones propuestas, 4 mejoras propuestas, 2 mejoras opcionales, 1 referencia cultural pendiente y 19 conservadas. Los otros 362 candidatos requieren revisión manual; el índice los mantiene explícitamente pendientes. Se conservan las voces, los identificadores, las variantes y los controles; las sugerencias no se reintegran directamente. Los ejemplos se revisan en su bloque y, para expresiones repetidas, cada contexto puede cambiar su sentido (いい度胸 elogio sincero frente a reproche o amenaza).

### Caso de Rozalin (Rozy)

CM621, evento 604, talk06_jp.dat, registro 926, 0x2BE07. La expresión 親の顔が見てみたいものじゃ es una crítica a cómo educaron al interlocutor y no una petición literal de conocer a sus padres. Adell descarta la estrategia más elaborada; Rozalin remata con burla aristocrática. Propuesta editorial: «Quisiera saber qué clase de educación te dieron tus padres». Se puede conservar el comienzo. La variante sugerida por el usuario transmite el sarcasmo, aunque “qué te hicieron” puede insinuar maltrato que no está explicitado. El texto actual se confirma en dos copias físicas de A09AJ, con fragmento final en los offsets absolutos de la ISO 0x33635C83 y 0x33786C83; inicios de filas previas 0x33635C03 y 0x33786C03. Las dos copias deberán corregirse en una futura reinserción aprobada. No se ha comprobado en binario cada una de las 29 intervenciones seleccionadas.

```sh
node scan_talk.mjs script/master/GAME_SCRIPT_MASTER.json talk_candidates.csv
```

La salida del escáner Node se comparó byte a byte con el inventario generado por primera pasada (idéntica). No asignar a otro blob las decisiones antiguas sin cotejo. Evaluar propuestas por sentido, carácter, relación, ironía, intensidad y continuidad, y comprobar controles/paginación en el compilador tras aprobación. No extrapolar la detección por patrones a cobertura semántica exhaustiva. El índice de candidatos y el archivo de decisiones son documentos de auditoría, no sustituyen el maestro.

## Próximo cierre

1. Probar las 76 ranuras de riesgo, especialmente las >=66, confirmar ruta y límites con PPSSPP y corregir sin pérdida semántica; repetir con DLC activos.
2. Revisar los candidatos TALK restantes según personaje y cada variante, ampliar inventario para expresiones sin patrones y verificar también ausencia de falsos negativos.
3. Solo tras la aprobación y el cotejo técnico, integrar correcciones en el acumulado desde la ISO JP original. Conservar imágenes manuales y todo avance aprobado. No crear un parcheador parcial ni declarar éxito de runtime antes de comprobarlo.

### Control adicional A/B estático 2026-12-26
Se reconstruyó A09AI revirtiendo solo el slot 113; SHA-256 exacto `79501491fcac1e9557bbdd28f6ded93d037d26ef70b055be992cf209df7b98fa`. El guard detecta el zombi real (66 bytes, GE66_RISK, 89 líneas sobre el umbral), y en A09AJ cambia únicamente el campo 59/2 a 56 bytes (88 líneas sobre el umbral). Se compararon las 489 filas de los dos inventarios: una única modificación, 59/2. Véase [QA A09AI](a09ai_qa.json). Esta comparación no sustituye la ejecución en emulador.
