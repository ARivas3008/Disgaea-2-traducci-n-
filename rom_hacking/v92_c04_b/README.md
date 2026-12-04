# V92-C04-B — 50,35 % acumulable

528 bloques completos de C03 + 111 de C04-A + 219 de C04-B = 858/1704 sin solapamientos de clave ni cuerpo original. Se ejecutó el aplicador combinado A+B sobre originales exactos ULJS00183: 2440 registros SCRIPTPACK, 78 START base, 76 por cada una de las cinco variantes DLC y 18 EDAT. Reversión exacta, metadatos y recursos ajenos conservados, recompresión LZS y cotejo por hash. La prueba original contiene 330 bloques nuevos, no las 528 traducciones anteriores.

**No se ejecutó la unión sobre C03:** no se recuperó el ZIP anterior ni sus recursos compilados. Se verificó que las claves originales de C03 reproducen los recuentos publicados de 2722 registros SCRIPTPACK, 297 START base y 289 por revisión DLC; A+B no los solapa. El aplicador entregado en el ZIP del chat exige los hashes exactos de C03 y comprueba cada cuerpo antes de escribir. En modo acumulativo se esperan 5162 registros SCRIPTPACK, 375 START base y 365 por variante DLC.

Modelo FontB provisional de 272 px y tres filas, con al menos las páginas nativas por turno y sin pérdida de palabras. C04-B: 431 turnos, 635 páginas frente a 582 originales, 1292 líneas. Se conservan comandos entre turnos. Dos bloques START tienen texto diferente en DLC y no se sobrescriben esas variantes. Fuente definitiva, glifo dos puntos, ISO y PPSSPP pendientes. No se publica ROM ni EDAT completos. El ZIP con código y deltas se entregó en el chat; [QA.json](QA.json) registra su hash y [COVERAGE.json](COVERAGE.json) distingue original verificado de fusión pendiente.

```sh
python apply_c04_ab.py --scriptpack SCRIPTPACK_C03.DAT --start START_BASE_C03.LZS --dlc DLC_C03 --output salida_C04_AB --allow-experimental
```
Adaptar rutas a los archivos reales. Requiere Python 3.10+ y g++. No aplicar primero C04-A, pues ya está incluido. No confundir la cobertura acumulable con el parche consolidado ejecutado.
