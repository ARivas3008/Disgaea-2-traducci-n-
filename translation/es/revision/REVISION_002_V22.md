# V22 — Revisión filológica y terminológica, lote 002

Fecha: 2026-12-03 (Perú).
Fuente JP narrativa: 432745937bc609b6cb23f56b2adc2e2eda58ac2f.
Guion ES anterior: 21113f0e0978d499ca24e73f6937bb3cc099675b.
Guion ES actualizado y releído: c0ee64c675c4afcadac67cab039e907c38d5a189.

## Revisión narrativa
Cotejo contextual JP-ES de 39 bloques consecutivos (líneas japonesas 554–1363, incluida la transición de sección; desde evento 2002101 registro 296 hasta evento 118 registro 960). Continúa los cuatro bloques de REVISION_001.md. Se revisaron variantes repetidas, base inicial, tutoriales 1–4, apertura del comercio y de la Asamblea. Acumulado de revisión detallada: 43/1704 (2,52 %). 19 de los 39 bloques modificados, 21 decisiones localizadas que afectan 24 sustituciones; otras tres apariciones de Alche City se normalizan como Ciudad de Alche, fuera del tramo, sin contarlas como bloques revisados íntegramente.

| Evento / registros | Original o concepto | Decisión |
|---|---|---|
| 2002141 / 369,370 | 兄ちゃん | Recuperar el tratamiento fraterno. |
| 2002321 / 696,697; 104 / 928 | 良心 | Conciencia moral, no pérdida de consciencia. |
| 2002201 / 475,476 | 悪魔っぷり | Puntuación natural del alarde. |
| 2002261 / 589 | レア | Unificar la categoría «Raro» con 588. |
| 2002301 / 659 | いたくているんじゃねぇよ | «por gusto», conservar voluntariedad. |
| 2002181 / 437,438 | 仕事サボっても | «si me salto el trabajo», igual en las dos variantes. |
| 2002161 / 405 | くださいッス | Recuperar cortesía sin borrar marca de voz. |
| 121 / 951 | 呼び出す | Desplegar, cancelar despliegue; armonizar con interfaz. |
| 117 / 958 | 回復させる | Llevar al hospital para recuperarse, no «recuperar compañeros». |
| 122 / 954 | お前を持ち上げて | Adell levanta a Rozalin; corregir sujeto. |
| 123 / 965; 124 / 968 | 敵強化＋５０％ | Refuerzo enemigo +50 %, según InProgramTxtDB 291. |
| 124 / 968 | そのパネルの色が変化する | Precisar que cambia el conjunto de paneles del mismo color, según el contexto del tutorial. |
| 105 / 932 | 天上人・身分卑しき者 | Jerarquía social, no seres celestiales. |
| 118 / 960 | 青または緑魔法使い | Maga azul o verde, distinguir de Mago calavera. |

El cambio Alche City → Ciudad de Alche es una decisión editorial de V22, no una grafía oficial verificada. Mantener Rozy como apodo de ロザリー, sin sustituirlo por Rozalin. No cambiar por ahora «gozaru», las marcas de los Prinnies ni etiquetas de hablante no certificadas.

## Sistema V3
Barrido de los 20 TSV de V2 para un conjunto delimitado de reglas JP-ES. 6108 campos examinados. 32 modificaciones terminológicas y 83 de nombres de escenarios (69 denominaciones japonesas cruzadas, 129 campos de dungeon.dat, 46 ya coincidentes). Se conserva el título editorial del guion como forma preferida, incluso artículos; no se certifica longitud de interfaz. No se aplican sustituciones globales ciegas: los cambios terminológicos se condicionan por el japonés original; se revisó concordancia de género de acusación. Los archivos V2 se conservan intactos. Los cuatro TSV en system/v3 son la edición de trabajo V3 y contienen la totalidad de las 6108 filas, 115 actualizadas.
- A1: 2261 filas, 91 cambios.
- A2: 1292 filas, 7 cambios.
- B: 1450 filas, 5 cambios.
- C: 1105 filas, 12 cambios.

Deltas: MAPAS_V22.tsv, TERMINOS_SISTEMA_V22_A.tsv, TERMINOS_SISTEMA_V22_B.tsv y TERMINOS_SISTEMA_V22_C.tsv. El alcance del barrido no es una revisión semántica completa de cada campo.

## Validación posterior a publicación
Se releyeron los cuatro TSV V3 y los dos guiones desde GitHub. 6108 claves únicas de sistema, 0 faltantes, 0 textos vacíos/inválidos, japonés idéntico al catálogo; 0 diferencias de multiconjunto en variables printf y marcadores inspeccionados. 1704 bloques JP y ES, claves en orden idéntico, 0 diferencias en secuencia por bloque de ￥ ＄ ＃ § ㍉ ω ξ 〃 Д ж π. Los símbolos de botones y otros controles no han sido certificados en binario. Sin modificaciones a ISO, EDAT o lotes narrativos históricos.

## Próximo paso
Continuar en evento 106, talk01_jp.dat registro 936, 0x2C85E. Quedan 1661 bloques sin revisión detallada; la revisión temática de sistema, los nombres de armas y habilidades, las alusiones culturales, las voces y la comparación con un parche español ejecutable siguen pendientes. No se ha certificado ese parche ni ejecutado PPSSPP en V22.
