# V84–V85 — Cierre editorial del conjunto de alertas transversales

Base V83 e4b65eef5a057cdfc0961e353bbf2cff14927df9; V84 bac02888c88b116b5e22b43adaf49751b4afdf91; V85 75cd83a9e2c13083845a944d09bdf77113d6100b. Fuente JP 432745937bc609b6cb23f56b2adc2e2eda58ac2f. El universo acotado es el conjunto de 201 pares término/bloque pendientes de coincidencia literal recalculados sobre V82; no es un inventario exhaustivo de menciones indirectas.

V83: 19 coincidencias recuperadas y 45 variantes contextuales conservadas (64). V84: 11 alertas corregidas y 124 variantes clasificadas (135), dos pendientes. V85: dos decisiones editoriales adicionales con respaldo del catálogo de sistema. Total 201/201 con decisión trazable: 32 correcciones/coincidencias recuperadas, 169 variantes contextuales. 100 % del conjunto de alertas, no 100 % de semántica integral ni comprobación independiente de cada variante.

## Cambios V84

12 líneas nuevas: tienda de suministros en presentación de tiendas; título de entrante Devorado vivo; Última parada del perfeccionista; Poder del dragón acuático; Capacidad milagrosa; Antífona; Fuerza de Defensa de la Tierra (dos líneas); Los Pillos en noticia de reunión del grupo; fanático de las armas; nombres de tres objetos en invocación de Pleinair (dos líneas). 124 alertas conservadas por razones de género/número, compuestos, anáforas y uso narrativo, documentadas en V84_RESOLUCION_ALERTAS_TRANSVERSALES_LOTE04.tsv. Ejemplos: ファイア dentro de サファイア no es Fuego; ストライク dentro de ストライクゾーン no es el personaje Strike; Phantom en el crossover no equivale al rango Fantasma errante; móvil, Prinnies, dominio del arma concreta y salas misteriosas son variantes válidas. Se conserva el doble sentido de まいにちいっしょ.

## Cambios V85

- Ocho bloques con 邪悪学園: Academia Maligna como forma breve y Academia Demoníaca Maligna cuando aparece 魔立邪悪学園. Criterio: base/char.dat registro 398 campo 1 (Director de la Academia Maligna), base/music.dat registro 80 campo 1, base/charhelp.dat registro 125 campo 1. Se armoniza también base/InProgramTxtDB.dat registro 1059 campo 0 en C V85.
- 2003049 (talk17_jp.dat registro 59, 0x5119): «Aquí yace la casera» según base/char.dat registro 455 campos 0 y 1 (Casera/Administradora de la pensión). El género no está marcado en el japonés; se adopta la decisión editorial V80, no una identificación visual independiente.

## QA y paquete de sistema
V85 releído en main: 12529 líneas y 1704 cabeceras idénticas a V84, 10 líneas cambiadas (6182, 6185, 7514, 7538, 7567, 7584, 7593, 10045, 10998, 10999), secuencia de controles y printf reconocidos idéntica. C V85 28777fc8581f7b946b98e8248fd24c65012749dd: 1 campo español cambiado respecto de C V80, columnas recurso/registro/campo/offset/japonés/estado idénticas; mismos registros. Para combinar el paquete editorial usar A1, A2, B de V80 y C de V85. No se modifica JP, binarios, ISO ni se ejecuta PPSSPP.

## Pendiente
La clasificación de este filtro queda cerrada. Sigue pendiente la certificación exhaustiva de todos los sujetos elípticos, referencias no lexicalizadas, relaciones entre escenas y grupos de campos, así como validación de variantes que requieran evidencia gráfica o externa (incluido género de Casera). No se declara 100 % semántico integral. El registro final conserva la historia de V83/V84 y las decisiones V85.
