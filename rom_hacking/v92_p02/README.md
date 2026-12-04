# V92-P02 — Reinserción nativa de tablas fijas

Continuación de [V92-P01](../v92_p01/README.md), sin modificar la traducción editorial ni rediseñar glifos. Se identificaron siete layouts de campos fijos en el START original y se comparó el inventario contra el JSON maestro fijado. Capacidades conservadoras: se incluye el NUL y nunca se invade la región siguiente.

| Recurso | Registros editoriales | Capacidad estimada compatible | Exceso estimado |
|---|---:|---:|---:|
| HABIT.dat | 125 | 124 | 1 |
| char.dat | 1000 | 946 | 54 |
| charhelp.dat | 431 | 244 | 187 |
| dungeon.dat | 218 | 73 | 145 |
| magic.dat | 744 | 410 | 334 |
| mitem.dat | 1216 | 735 | 481 |
| music.dat | 172 | 170 | 2 |

La prueba local real sobre dungeon.dat escribió 73/218 entradas, dejó 145 intactas, conservó datos no textuales y recompuso START con verificación de descompresión. Se trata de una prueba estática independiente, sin fuente incorporada; los hashes están en QA_LAYOUTS.json. Los otros seis resultados de ajuste son estimaciones, no una ejecución de reinserción completa. El nuevo script comprueba cada entrada por registro, campo, offset y JP exacto y produce un informe de bloqueos. No fue ejecutado de extremo a extremo durante esta publicación.

## Reproducción
Desde raíz del repo con Python 3.10+ y el START original local:

```sh
python rom_hacking/v92_p02/reinsert_fixed.py START_JP.LZS START_AUDIT.LZS
python rom_hacking/v92_p02/reinsert_fixed.py START_JP.LZS START_DUNGEON_TEST.LZS --table dungeon.dat --allow-partial
python rom_hacking/v92_p02/reinsert_fixed.py START_JP.LZS START_FIXED_TEST.LZS --font-dec START_JP_V91_P01.dec --allow-partial
```

Sin --allow-partial solo se genera informe. Con dicha opción se obtiene un START de prueba, nunca release. No se distribuyen archivos originales ni binarios del juego.

## Pendientes
- Resolver desbordamientos sin truncar ni acortar el texto editorial arbitrariamente: revisar los lectores de campos fijos del motor y sus límites; cambiar stride requiere modificar consumidores, no solo ampliar DAT.
- InProgramTxtDB, talk00 y script00 necesitan análisis de segmentación y referencias; otras tablas del inventario están fuera del START base.
- Adaptar variantes DLC con sus datos propios, recomprimir, reconstruir ISO y probar en PPSSPP.
- Usar exclusivamente el maestro fijado y V91; no repetir la traducción ni los glifos.
