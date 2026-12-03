# V10 — Inventario e identificación de interlocutores
## Alcance
Guion JP (blob 432745937bc609b6cb23f56b2adc2e2eda58ac2f): 1704 bloques, 5718 intervenciones etiquetadas, 161 IDs faciales y 1 ID nominal explícitos bajo etiqueta desconocida. El recuento es de intervenciones editoriales, no de comandos nativos ni de cada línea de diálogo. Se preservan las claves de evento, archivo, registro, offset, línea JP y ordinal de intervención. No se modificaron los guiones.

## Resultados
| Estado | Intervenciones |
|---|---:|
| Etiqueta previa de personaje/rol (no revalidada contra binario) | 3977 |
| Identidad corroborada textualmente | 743 |
| Función explícita o rol asociado; nombre individual no necesariamente conocido | 420 |
| Texto de sistema/opciones identificado | 194 |
| Etiqueta previa de sistema inferida | 31 |
| Candidato | 231 |
| Candidato previo (jueces Toro/Kuro) | 48 |
| Pendiente sin ID | 44 |
| Pendiente con ID | 1 |
| Bloque mixto por desglosar | 29 |
| Total | 5718 |

De las 1662 etiquetas inicialmente desconocidas: 743 identidades corroboradas, 420 funciones, 194 textos no atribuibles a personaje (1357/1662 = 81,65 % con identificación o naturaleza del texto sustentada). Quedan 305 entre candidatos, pendientes y bloques mixtos, además de 48 inferencias previas. No se considera cerrado el 100 % de identificación exacta: las 3977 etiquetas heredadas también requieren reconciliación binaria y 31 etiquetas de pantalla son inferidas. Las identidades corroboradas incluyen atribuciones por familia y función nominal, no certificación binaria individual.

## Evidencias
- Aldeanos: comparación de diálogos CM110, ref inglesa líneas 580–640, con lápidas JP 2002508–2002516; preservar grafía japonesa y nombre inglés como referencia separada.
- Coliseo: comparación CM62B y CM710, ref inglesa 4819–4900 y 5390–5460; las transliteraciones inglesas no certifican nombres japoneses.
- Pleinair: rostro 6330 y epílogo 1216, según V6/V9; demo 1451–1452 con rostro 400.
- Fubuki transformado: rostro 6540, evento 1009, JP 10571–10590.
- Eleanor: rostro 2042, eventos 608/609, JP 6916–6945 y 6998–7002. El mismo rostro en encuentros 3005 no se asigna automáticamente a Eleanor.
- Director Gurosawa: rostro 2092, evento 1802, JP 16223–16239.
- Akuranger rosa, Gran actriz y Protagonista B: 1704, 1805 y 1905, secuencias de incorporación JP 15654–15676, 16403–16411 y 16854–16865.
- NPC de servicios y familia de Axel: lápidas contiguas y etiquetas de función; asociación contextual, no tabla nativa de retratos.
- Clones de Kurtis: 710/720/730/740, ref CMKD1/CMKD2; ordinal individual no certificado.
- Demos: 320–410 con nombre explícito; 420–490 con ID pero sin nombre en texto.
- Bloques 27 y 4800 pueden contener narrador y voces citadas: no tratar como un solo hablante ni como texto exclusivamente de sistema.

## Pendientes
Revisar 353 filas de la cola, desglosar diálogos mixtos, confirmar los nombres individuales de NPC con rostro reutilizado, validar atribuciones heredadas y determinar los IDs nativos ausentes. Los roles colectivos y textos sin interlocutor no deben recibir nombres inventados. El entorno de ejecución no respondió (ClientError en dos intentos de acceso); en esta revisión no se reabrió la ISO ni se ejecutó PPSSPP. Se utilizaron los guiones extraídos, el catálogo de sistema y la transcripción inglesa suministrada. El informe V9 aporta evidencia histórica, no prueba nueva de ejecución.

## Integridad
{"rows":5718,"uniqueLines":5718,"uniqueBlocks":1704,"sourceMismatch":0,"wrongWidth":0,"pending":353}
- Mapa V10: d9a5692139da4f43574491997107fbd5796af40d
- Catálogo contextual: 919c7131e0e5daee5db48f6ac9ed10b9a6b777e3
- Cola de revisión: INTERLOCUTORES_PENDIENTES_V10.tsv
