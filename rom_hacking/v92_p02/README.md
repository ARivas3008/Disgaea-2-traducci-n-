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

---

# V92-P02 — Tablas nativas del START base

**Texto fijado:** GAME_SCRIPT_MASTER.json, blob 95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45, generado desde V90-P09 y los cuatro TSV finales. No se abrevia, corrige o trunca ninguna traducción.

Se recuperó START_JP.LZS original (SHA-256 16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18), y SCRIPTPACK.DAT (SHA-256 9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812; 34 recursos). La extracción local de los siete formatos fijos comprobó los campos, terminadores y padding NUL. Las 5.011 claves y textos JP coincidieron por huella FNV-1a con el inventario maestro. El aplicador exige además SHA-256 del recurso y cotejo byte a byte de cada campo JP.

- PATCH_PLAN.json: 3.906 campos fijos (2.697 sustituciones que caben, cinco idénticos y 1.204 bloqueados) y 1.105 cadenas variables. Es un plan, no una ejecución de los 3.906 cambios sobre el START local.
- InProgramTxtDB.dat: binario generado de 25.600 bytes para 1.105 cadenas. La reconstrucción del original de 18.992 bytes desde cabecera, cadenas, separadores dobles NUL y alineación 16 fue idéntica byte a byte. La versión española sigue siendo experimental; falta validar que el motor admite el nuevo tamaño.
- apply_native.py: aplicador reproducible y reconstrucción de directorio interno con offsets acumulados. Reutiliza el compilador V92-P01 y la fuente local. La salida LZS de literales es deliberadamente no optimizada. No modifica ISO ni EDAT, no está probada en PPSSPP. El aplicador completo no se ejecutó contra el master local en esta sesión.
- QA_STATIC.json: recuento y limitaciones.

## Uso desde la raíz

```sh
python rom_hacking/v92_p02/apply_native.py START_JP.LZS START_JP_PRUEBA.LZS --font-dec START_JP_V91_P01.dec --allow-partial
```

Sin --allow-partial no se escribe START, solo informe. No usar como traducción completa. No se distribuye el START original ni el START reconstruido completo. Los offsets son los de la revisión original. Quedan 2.801 entradas fuera de las tablas procesadas (1.704 narrativas + 1.097 de sistema), además de 1.204 desbordamientos; no se certifican las variantes DLC ni el motor. El objetivo de 100% requiere resolver estos bloqueos sin alterar el texto y comprobar cada salida en PPSSPP.
