# V93-N01 — Narrativa nativa parcial

20 bloques maestros nuevos, 100 registros físicos, 7 reconstrucciones reversibles y 18 EDAT. Dos reconstrucciones independientes produjeron la misma ISO con sistema y FontB de S02. El ancho 272 px y las tres filas son provisionales. Un bloque DLC04 evento 1474 queda intacto por desbordamiento de líneas vacías nativas. No hay certificación PPSSPP.

COVERAGE.json concilia las 1704 claves: 1066 históricas identificadas + 20 nuevas = 1086. C05 reporta 81 adicionales pero no se recuperó su manifiesto exacto. Total potencial documentado 1167, no una fusión binaria histórica. Quedan 618 claves sin confirmación individual (537 si se incluye el agregado C05). El maestro permanece inalterado.

PLAN.json y SPLITS.json fijan el plan ejecutado. QA_SUMMARY.json registra hashes y resultados. El ZIP entregado en la conversación contiene el aplicador probado, QA detallado, deltas de registros reversibles y dependencias S02; no contiene la ISO ni EDAT completos. Para reconstruir desde originales ULJS00183: extraer ZIP, instalar numpy y g++ C++17, ejecutar `python apply_narrative.py original.iso directorio_dlc salida_n01`. No usar Python -O. El directorio de salida debe ser nuevo. El ZIP es necesario para ejecutar el aplicador, no está incluido en Git.
