# V91-P02 — Game Script maestro

Inventario editorial de Disgaea 2 PORTABLE (ULJS00183), consolidado sin reescritura de V90-P09 y los cuatro TSV definitivos. [Español](GAME_SCRIPT_ES_MASTER.txt) · [Japonés](GAME_SCRIPT_JP_MASTER.txt) · [JSON bilingüe](GAME_SCRIPT_MASTER.json) · [Auditoría](QA_MASTER.json).

1.584 bloques de narrativa base + 120 DLC + 6.108 entradas de sistema (5.973 base, 135 DLC) = 7.812 registros. Se conservan 154 secciones, incluidas 13 sin diálogo independiente confirmado y EXTRA sin reclasificación. Sistema ordenado por ámbito y recurso (28 recursos). Se conservan encabezados, variantes, offsets, estados, notas, saltos y texto de origen. JSON es el inventario bilingüe estructurado; los TXT son vistas de lectura de la misma entrega.

## Reproducción
Desde la raíz: `node script/master/build_master.mjs . script/master`. El generador verifica las seis fuentes fijadas por blob SHA-1, reconstruye exactamente sus textos y verifica cardinalidad, claves únicas y secuencia de marcadores narrativos seleccionados. Para próximas revisiones, actualizar fuentes fijadas y regenerar; no editar las tres representaciones de forma independiente.

## Límites
Cobertura del inventario recuperado, no de todos los textos posibles del juego. Se mantienen los estados provisionales de las tablas, sin reinterpretarlos como validación binaria. Los offsets son de origen. No incluye imágenes, vídeos, candidatos no confirmados ni comandos sin interpretar. No se certifica la reinserción ni PPSSPP.
