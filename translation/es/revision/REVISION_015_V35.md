# V35 — Cotejo contextual cultural, lote 1

Base V34: e3201d698d31a4bb70471ff4f29a86f7f81cd4de. JP 432745937bc609b6cb23f56b2adc2e2eda58ac2f; ES 6b22f93fa0ff7e01d53ea847ee6700d839e56f88. 

## Alcance real
Se retoman las filas con estado cotejar_variantes u origen_pendiente del inventario V34: 148 pares marcador/bloque en 109 bloques. Se revisan los primeros 38 bloques de ese subconjunto en orden físico del guion, desde línea JP 1984 (2002202/talk01_jp.dat/477/0x185C1) hasta bloque 1010/talk10_jp.dat/938/0x2CC2C, líneas 10650–10694. No es una segunda lectura continua de todas las líneas entre estos límites: se cotejaron los pasajes de los marcadores y, cuando fue necesario, el bloque completo.

[Cotejo por línea](COTEJO_CULTURAL_V35.tsv): 53 filas, 52 conservadas, 1 corregida. Restan 95/148 filas y 71/109 bloques de la cola V34. Se mantienen las 42 filas previamente etiquetadas con criterios de conservación/corrección en V34 como tales, sin certificarlas como nueva lectura individual. Próximo bloque exacto: 1102/talk11_jp.dat/922/0x29C2D, línea JP 10766. No saltar este punto.

## Corrección
Evento 1006, talk10_jp.dat, registro 930, 0x2B6DD, línea JP de encabezado 10408: «entre los pechos de una modelo de revistas» → «entre los pechos de una modelo de revistas de fotografía sensual». グラビアアイドル alude a una celebridad de modelaje fotográfico de revistas, no a una estrella musical. Fuente lexicográfica: https://kotobank.jp/word/%E3%81%90%E3%82%89%E3%81%B3%E3%81%82%E3%81%82%E3%81%84%E3%81%A9%E3%82%8B-485660 . Adaptación contextual; no añadir prendas ni detalles ausentes del JP.

## Nueva referencia
Evento 709, talk07_jp.dat, 936, 0x2DDBC, encabezado JP línea 8125: 諸行無常、盛者必衰。Dos máximas budistas presentes en el comienzo de Heike monogatari. El contexto de despedida solemne de Tink permite una lectura paródica. Conservar «Todo cuanto existe es transitorio; todo esplendor acaba decayendo. Cuán fugaz es la vida, gozaru.» Coincidencia textual de las máximas confirmada; intención autoral no demostrada. Fuentes: https://www.artm.pref.hyogo.jp/bungaku/kikaku/heike/ y https://crd.ndl.go.jp/reference/entry/reference/show?asc=desc&dtltbs=1&id=1000102987&ldtl=1&mcmd=25&ndc1=913&ndc_lk1&page=ref_view&pg=71&st=update (referencia bibliotecaria, ID 1000102987).

## QA posterior a publicación
{"blocks":1704,"es":1704,"unique":1704,"blockDiff":0,"rows":53,"invalid":0,"lines":12529}. El TSV se comprobó contra clave, marcador y línea JP. Se conserva número de líneas ES, claves y secuencias de control conocidas. Guion actualizado en commit 47001f0ac90128dba1426226125849a239331407; cotejo en 8e4291447943df59a0b03374d1efe7e78a1d0659.

## Seguimiento
53/148 = 35,81% de la cola de V34 revisada en V35; 38/109 = 34,86% de bloques de esa cola. No equivale a porcentaje exhaustivo del apartado 5. Estimación orientativa de apartado 5: 80% (antes 75%), no medición certificada. Sin avances nuevos en los otros apartados ni validación binaria/PPSSPP. Pendientes: 95 filas, referencias no inventariadas, cultura del sistema, recursos audiovisuales.
