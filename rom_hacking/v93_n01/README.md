# V93-N01 — Narrativa nativa parcial

20 bloques maestros nuevos, 100 registros físicos, 7 reconstrucciones reversibles y 18 EDAT. Dos reconstrucciones independientes produjeron la misma ISO con sistema y FontB de S02. El ancho 272 px y las tres filas son provisionales. Un bloque DLC04 evento 1474 queda intacto por desbordamiento de líneas vacías nativas. No hay certificación PPSSPP.

COVERAGE.json concilia las 1704 claves: 1066 históricas identificadas + 20 nuevas = 1086. C05 reporta 81 adicionales pero no se recuperó su manifiesto exacto. Total potencial documentado 1167, no una fusión binaria histórica. Quedan 618 claves sin confirmación individual (537 si se incluye el agregado C05). El maestro permanece inalterado.

PLAN.json y SPLITS.json fijan el plan ejecutado. QA_SUMMARY.json registra hashes y resultados. El aplicador exacto, NARRATIVE_QA.json y RECORD_DELTAS.json fueron recuperados del paquete original V93-N01 y publicados en Git. Las dependencias S01/S02 también se conservan con sus hashes originales.

Desde un clon, instalar numpy y g++ C++17 y ejecutar:

```sh
python rom_hacking/v93_n01/apply_narrative.py original.iso directorio_dlc salida_n01
```

No usar Python -O. El directorio de salida debe ser nuevo. Ya no se requiere el ZIP del chat. La recuperación volvió a ejecutar el aplicador contra los originales locales y obtuvo la misma candidata de 862781440 bytes, SHA-256 78ef7dc01b1f14751529a38a6bd7ed98194da4d1f4d056030e105473011689db, 18 EDAT y reversión exacta. Esta prueba no certifica PPSSPP ni integra los deltas gráficos o narrativos históricos ausentes.
