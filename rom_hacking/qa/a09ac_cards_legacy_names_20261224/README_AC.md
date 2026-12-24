# A09AC — cartelas de Pringer X y diagnóstico de nombres antiguos (24/12/2026)

Base exacta A09AB, acumulativo aplicable a la ISO JP original. DLC: acumulativos diferenciales desde los 18 EDAT A09M exactos, conservando A09AB (5 variantes).

## Cartelas
El extractor del máster narrativo excluye las instrucciones no analizadas; se revisaron directamente los comandos 0x32 CP932 de script00.dat, cotejando el glosario narrativo consolidado V36 para «Pringer X: Gō» y «tres grandes maestros feroces». Se identificaron 20 líneas completas en la ISO y 23 en los DLC. Las 393/399 apariciones son cuadros sucesivos, no 393/399 frases distintas. Los cuatro comandos de las cartelas corregidas previamente se preservan. Las frases restantes son traducciones directas del japonés, abreviadas donde los campos fijos obligan; no se afirma que consten literalmente en el máster, que excluye estos comandos. El código convierte los prefijos de animación proporcionalmente, conserva cada longitud y terminador, aproxima la anchura total de los cuadros progresivos manteniendo el ancho y los saltos originales y verifica que ningún otro comando cambie. Se preservan los bancos de audio, EBOOT, las demás entradas START y las partidas. Validación estructural; falta visualización de las escenas en PPSSPP.

## Nombres antiguos
La comparación A09Y → A09Z muestra dos rutas nativas para letras CP932 de ancho completo: 8260–8279 (A–Z) y 8281–829A (a–z), tanto medición como dibujo, además de la corrección del cursor de edición. Se reprodujeron las instrucciones MIPS aisladas para las 52 letras y ambas rutas. A09AB conserva estas instrucciones y A09AC conserva íntegro EBOOT de AB. Por ello un nombre antiguo con esas letras debe usar la representación compacta sin recrear el personaje. Espacios reales y otros caracteres ajenos a esos rangos no se normalizan por esta prueba. No se probó una partida real que contenga un nombre antiguo conocido; no se modifica ningún guardado.

## Reproducción
Reutilizar las dependencias de rom_hacking/qa/a09ab_vote_pagination_20261223 (fix_vote.py, reflow.py, pag_probe.py, probe_more.py, native_b.py, probe.py, fit.py, vcdiff.py, make_recovery_v.py, exact_lzs.cpp) en el directorio de trabajo con los tres scripts AC. Compilar exact_lzs y proporcionar la ISO original, xdelta A09AB, ZIP A09M y ZIP diferencial A09AB. Revisar hashes y manifiestos.
No se publican ISO, EDAT completos, bancos sonoros ni texturas. Los deltas acumulativos se entregan al titular en Biblioteca.
