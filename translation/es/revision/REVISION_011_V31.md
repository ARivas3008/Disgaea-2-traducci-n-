# V31 — Auditoría estructural, reconciliación y primer cotejo terminológico

## Estado y trazabilidad
- Partida: V30, commit 04ad23d7f3a44ea7e5eb98cec3c8eeeb1b452f59.
- JP inmutable: blob 432745937bc609b6cb23f56b2adc2e2eda58ac2f.
- ES V30: blob 39305934274d6921cf5f39e13c8e88b2959d93ba; ES V31: 8b9c182dd71a086f96dec7e39caffa2514ac49e3 (solo encabezado editorial, commit 5207199860676619645593386a8138b8e046406c).
- Se releyeron ambos archivos publicados. Desde el primer evento hasta EOF, el ES V30 y V31 es idéntico. Sin modificación de diálogos ni binarios.
- V30 registró 197 ajustes, 69 bloques corregidos y 24 conservados; recorrido editorial 1704/1704 según sus informes.

## Verificación ejecutada
Se extrajeron encabezados con clave compuesta (archivo, evento, registro, offset) y se compararon en orden; secuencias de ￥ ＄ ＃ § ㍉ ω ξ 〃 Д ж π por cuerpo; secciones por separadores editoriales; metadatos de ocurrencias y paquete DLC. Resultados: 1704 bloques en cada guion, 1704 claves únicas por guion, cero discrepancias de clave, orden, secuencias de control y metadatos. 154 secciones en cada guion, misma secuencia; cero discrepancias de sección por bloque. Estas comprobaciones no garantizan el significado de los códigos ni las restricciones de longitud binaria.

## Reconciliación de tablas
[mapping/DISGAEA2_section_map_V31.tsv](../../../mapping/DISGAEA2_section_map_V31.tsv), blob 6e549f93c219f5dc60e0506f24d3f108b955f8ae, commit 363ee2f6108cb38f603bbe3ef18b0105924a8ba3, releído tras publicar: 1704 filas. De 1120 filas anteriores, todas sus claves están en el guion: 1081 con sección igual y 39 con distinta granularidad (PSP1→PSP:15; PSP2→PSP:8; PSP3→PSP:8; PSP4→PSP:8). Las 120 filas DLC conservan sección y paquete. Las 584 filas nuevas se derivan del guion JP, todas bajo EXTRA; 1092 EXTRA en total. Se preservan los CSV originales. Esto cierra la diferencia de inventario editorial, no la clasificación narrativa ni la comprobación binaria independiente.

## Primer control terminológico (presencia por bloque)
| JP | ES vigente | Bloques JP | Bloques sin término ES |
|---|---|---:|---:|
| ゴザル | gozaru | 45 | 0 |
| 前科§犯 | § antecedentes penales | 120 | 0 |
| トロの拳 | Puño de Toro | 3 | 0 |
| クロの剣 | Espada de Kuro | 3 | 0 |
| トロの槍 | Lanza de Toro | 3 | 0 |
| トロの弓 | Arco de Toro | 3 | 0 |
| クロの銃 | Pistola de Kuro | 4 | 0 |
| トロの斧 | Hacha de Toro | 3 | 0 |
| クロの杖 | Bastón de Kuro | 3 | 0 |
| エカルラート | Écarlate | 1 | 0 |
| シャルトルーズ | Chartreuse | 1 | 0 |
| ワサビニコフ | Wasabinikov | 2 | 0 |
| 魔界裁判所 | Tribunal Demoníaco | 122 | 0 |

Prueba de presencia, no cotejo semántico de cada ocurrencia. Catálogo de sistema JP blob 490e6acc1ca946bec4dc8a8361a022d405623542: las siete armas constan en base/mitem.dat registros 601–607; Chartreuse en base/magic.dat 368 y 09/magic.dat 368; Confine en base/magic.dat 367 y 09/magic.dat 366. Écarlate y Wasabinikov no aparecen literalmente en el catálogo; el primero es nombre pronunciado en el diálogo y no se debe imponer al menú (09/magic.dat 361 contiene 水竜の能力！). Preservar distinción. Los nombres españoles de interfaz siguen provisionales.

## Referencias puntuales
- Evento 2672001, registro 900, talk00.dat: Kuro modifica la frase emblemática de Golgo 13 mediante su pronombre y muletilla. Fuente externa: https://www.saito-pro.co.jp/archives/5593 . Mantener «¡No te pongas detrás de mí! Miau.»; alusión de alta confianza, sin certificación de intención del autor.
- Evento 2668001, registros 932/888: combinación de puño y 世紀末 sugiere parodia de Hokuto no Ken; conservar el doble sentido apocalíptico, no añadir el nombre de la obra al diálogo. Hipótesis contextual.
- Evento 101, talk01_jp.dat registro 920: la referencia inglesa proporcionada (CMP02, líneas 364–367) menciona Clown Shoes entre los ingredientes; el JP visible no enumera ese elemento. No importar ese añadido desde el inglés. Comparación puntual, no cotejo exhaustivo de la referencia.
- Wasabinikov, otras parodias y muletillas: conservar provisionalmente hasta prueba adicional.

## Pendientes reales
- Clasificar EXTRA, confirmar activaciones e interlocutores; reconciliar división PSP con escenas nativas.
- Completar cotejo cultural y terminológico, comparación por clave con el parche español existente (no identificado inequívocamente entre los archivos accesibles) y referencia inglesa.
- Auditar extracción de sistema, candidatos, gráficos/vídeos; validar codificación, controles y longitudes; reinserción reversible y PPSSPP. No se realizaron estas pruebas en V31.
- Próximo punto seguro: no hay otro lote de diálogo JP después de V30; continuar con los pendientes anteriores en una fase separada. No elevar la cobertura técnica ni filológica a 100 %.
