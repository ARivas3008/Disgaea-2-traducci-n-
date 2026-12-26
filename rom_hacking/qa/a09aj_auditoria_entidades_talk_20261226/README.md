# A09AJ — auditoría de previsualización de entidades y pragmática del TALK
Fecha: 2026-12-26 (Lima). Auditoría de solo lectura; no cambia el máster, la ISO ni DLC.

**Base comprobada:** A09AJ japonesa acumulativa, SHA-256 a50346d8e42047ce6e6812725cbb8a7e17049f4e366d28837be440921997e2c4. JP original SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. Rama acumulativa, padre 2870a3d562e749d2b969d673279ed6117815b916. Fuentes editoriales: script/master/GAME_SCRIPT_MASTER.json, translation/es/CRITERIOS_Y_GLOSARIO.md. Máster source_commit 78b7bb58cddabf55a261a03fac6458ade3575ab2.

## 1. Entidades
En la reparación anterior se comprobó A/B con la vista previa de la clase 2030 (Zombi): la tercera descripción de 66 bytes nativos hacía desaparecer la figura; su sustitución por 56 bytes la restauró. La secuencia de animación original 1001 se conservó. No se determinó la capacidad exacta de la zona temporal ni que toda cadena de igual longitud produzca la desaparición. Por tanto, las bandas de riesgo son una herramienta de triaje, no un diagnóstico de que todos los casos fallen.

Se extrajo START_JP.LZS de las dos ISO y se analizaron las tablas char.dat (500 registros, 246 bytes por registro) y charhelp.dat (163 fichas de 152 bytes, tres campos de 50 bytes y un identificador de 16 bits al final). Se verificaron los identificadores en JP y AJ. Se resolvieron los marcadores ~@NNNN@~ al banco EBOOT (base 0x18f000, stride 112), midiendo bytes reales hasta NUL; se conservaron también los campos inline, el índice de ficha y los offsets. El vínculo char.dat->charhelp.dat usa el ID de ayuda de 16 bits del offset +84. Los registros de entidad y sus IDs nativos están en el TSV.

- 163 fichas / 489 campos; 431 no vacíos.
- 475 de 500 registros de char.dat enlazan una ficha presente; 25 no enlazan esta tabla (incluyen NPC y objetos especiales; no se certifica su vista previa con esta prueba).
- 401 campos <=56 (343 no vacíos y 58 vacíos); 64 de 57–65; 24 >=66.
- 88 campos en 67 fichas requieren triaje (al menos una línea >56); 24 en 21 fichas llegan a la longitud anterior al arreglo del zombi o la superan. 19 de esas 21 fichas enlazan 63 registros de entidad.
- Tercera línea: 25 >56, 10 >=66; 8 de esas fichas enlazan 26 registros de entidad. Dos IDs de ficha sin correspondencia en char.dat (3997/3999) se conservan como casos no resueltos, no entidades verificadas.
- Zombi, ficha 2030: 56, 53, 56 bytes en A09AJ (corrección ya presente). Las variantes de clase enlazadas comparten la ficha.
- Los 25 registros sin ficha son 780, 2300, 2301, 2302, 2600, 2601, 2602, 2908, 2916, 2917, 2918, 2919, 2948, 4001, 4010, 2980, 2981, 2982, 2983, 2984, 2985, 2986, 2987, 3050 y 3055. No se deben contabilizar como libres de errores por ausencia de texto.

### Prueba prioritaria de la misma línea que Zombi
| Ficha | Entidad/familia | Bytes línea 3 |
|---|---|---:|
| 23 | Priere, Reina demonio | 71 |
| 1180 | Caballera mágica y variantes | 66 |
| 340 | Dark Eclair | 66 |
| 390 | Hanako, deidad demoníaca | 78 |
| 1200 | Soldado angelical y variantes | 79 |
| 2230 | Ifrit/Entei y variantes | 71 |
| 3023 | Gran actriz, superestrella | 71 |
| 3024 | Protagonista B, ángel masoquista | 79 |
| 3999 | Sin vínculo en char.dat | 71 |
| 3997 | Sin vínculo en char.dat | 76 |

Otros campos de riesgo: Fantasma (66, línea 1), ninja femenina (68, línea 1), Taro (72, línea 2), robot de copia (70/71, líneas 1/2) y culminación de la tecnología (88, línea 1). El archivo previsualizaciones.tsv incluye los 489 campos, el texto solo en líneas de riesgo o Zombi, los IDs y las longitudes. No se reinsertó ningún texto.

**Validación dinámica pendiente:** esta sesión no dispone de pantalla activa/servidor X para repetir la prueba anterior en PPSSPP y no se ha probado cada clase en la Asamblea. Probar las 8 familias enlazadas de tercera línea >=66 primero, con partida normal y arranque en frío; comparar con JP y AJ el sprite, fotogramas, paleta y descripción. Si falla, acortar solo el campo correspondiente a <=56 bytes como prueba A/B, preservar los índices/otros datos; probar 57–66 si se quiere determinar el límite verdadero. Después repetir clases de líneas 1 y 2, y las de 57–65. Revisar por separado las fichas inyectadas por DLC instalados: esta auditoría binaria cubre la ISO A09AJ, no 18 EDAT independientes. No se declara que ninguna otra entidad falle, ni que todas estén corregidas.

## 2. Auditoría de intención discursiva y voz
Se recorrieron 1704 registros narrativos del máster (1584 base y 120 DLC; 154 secciones, 13 sin bloque independiente confirmado). Se segmentaron mediante cabeceras de hablante JP/ES (5722 segmentos JP detectados; la segmentación no equivale a un total canónico de intervenciones). Se alinearon 5234 mediante nombres recurrentes/anclas de hablante en orden; la alineación es auxiliar y requiere control manual, especialmente cuando hay cambios de hablante sin etiqueta, variantes o NPC no identificados.

El primer filtro de expresiones japonesas y marcas de voz obtuvo 1058 candidatos; una segunda búsqueda de modismos adicionales añadió 33 sin duplicar claves. Resultado: 1091 ocurrencias candidatas en 525 registros, 48 de ellas en DLC (35 registros DLC). No representan 1091 errores. Hay 214 candidatos prioritarios por construcción idiomática, ironía/cortesía, retórica/amenaza, pragmática o crianza; los otros 877 son marcas de registro/voz/coloquialidad. El índice conserva los casos que requieren alinear y cotejar. Los filtros no detectan todos los matices posibles.

### Revisión individual contextual hecha en esta pasada
56 intervenciones seleccionadas, con localizador nativo y notas; 43 conservar, 4 ajustes de prioridad alta, 5 ajustes medios, 4 casos a revisar por voz/contexto. 1035 candidatas no tienen aún dictamen. De las 214 prioritarias, quedan 158 por dictaminar. No hay equivalencia entre candidato, expresión única y error; variantes se mantienen con su ubicación. Las propuestas son editoriales, no integradas y no verificadas todavía contra el ancho nativo de 3 líneas. No se reescribe masivamente el TALK.

Caso de la captura: CM621, evento 604, talk06_jp.dat, registro 926, offset 0x2BE07, turno JP 28. Rozalin reprocha a Adell su obsesión por el combate inmediatamente después de defender el ataque frontal como estrategia. 親の顔が見てみたい no significa literalmente querer conocer a los padres: es un reproche a los modales, carácter o crianza. «Quisiera saber cómo te han criado» mantiene la ironía sin inventar que los padres debieran haberle hecho algo malo. Es una propuesta de revisión, no una modificación aplicada.

**Criterio:** analizar función en escena, receptor, relación jerárquica, marcas de tratamiento y voz, no sustituir palabras por reglas globales. Rozalin habla como aristócrata (desdén, autoridad, formas escogidas); Adell es directo sin vulgaridad gratuita; Axel grandilocuente, Etna mordaz, Hanako infantil y astuta, Tink cortés o brusco según estado; Yukimaru conserva servidora/gozaru; Prinny conserva colega cuando procede. El mismo さすが puede ser elogio sincero, ironía contextual o autobombo: revisar individualmente. El texto a integrar tendrá que conservar orden de controles, hablante y ventanas, probar tres líneas y métricas reales; no cambiar las animaciones, audio ni gráficos aprobados.

Archivos:
- audit_previews.py: auditoría nativa reproducible de solo lectura (Python 3).
- previsualizaciones.tsv: inventario de fichas y riesgo.
- talk_indice_candidatos.tsv: localizadores para continuación de la auditoría de todo el máster.
- talk_revision_manual.tsv: 56 evaluaciones con fragmento, propuesta y fundamento.

No se incluye una ISO ni un nuevo xdelta: esta es la auditoría solicitada, no una corrección acumulativa. A09AJ permanece intacta.
