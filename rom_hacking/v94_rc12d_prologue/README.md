# RC12D — Refinamiento de glifos nativos del prólogo
Base: RC12C. No se cambia la traducción JP→ES, las 11 regiones japonesas, la CLUT, el atlas decorativo, el guion ni las fuentes de diálogo.

## Donantes
- anm7101.dat EN: 23 minúsculas y signos, extracción por vecindad de píxeles de núcleo (índice >=12), margen lateral de 6 px y restauración aproximada del halo oscuro en zonas compartidas. No se reemplaza el núcleo por tipografía externa.
- anm9001.lzs EN, atlas 146: E/U/Y originales ornamentales. Se adapta su silueta a las métricas del prólogo, atenúa remates de E y amplía el arco inferior de U; no son glifos idénticos al lettering del prólogo.
- anm8310.dat, bloque 2 plano 1: z de «Rozy», recorte [198:211,53:69], adaptación de inclinación y grosor.
- q reflejada de p; á/í/ó con un fragmento diagonal de x. Se mantienen las palabras y los signos históricos. Las formas adaptadas y la reconstrucción de halo son decisiones de diseño pendientes de aprobación.
- Escala título 87.32394 % uniforme. Cuerpo 68.62745 % horizontal y 78 % vertical (compresión horizontal relativa 12.02 %), para encajar sin alterar la animación. Conversión EN→JP en RGBA premultiplicado y cuantización a la CLUT original.

## Verificación
512×512, 4bpp, 131072 bytes. Offset 610682240. 44251 bytes y 80501 índices modificados. Roundtrip exacto, delta XOR reversible, igualdad de índices fuera de las 11 regiones. SHA256 plano ES 30e02999895c40a73de3807212bf1d3295758d8bc8a5e7feee73cf3a7924e4ca; miembro ES 365654eae84a4dad400e1e63910d13e243d1fd62f7cdd42a58e1e3e987a5e67d; manifiesto 9ad6e224d0fcf9569cdf628d49663e58c154c4e232054bc2903078b40432b309. Generador local extraído de las operaciones ejecutadas y vuelto a ejecutar con PNG y manifiesto idénticos byte a byte; código publicado equivalente, no ejecutado desde clon.

## Reproducción
```sh
python rom_hacking/v94_rc12d_prologue/generate_prologue.py original_JP.iso original_EN.iso alfabeto_EN.png anm8310_b2_p1_EN.png salida
```
Los dos PNG donantes son las extracciones RC11Z/RC12A, verificadas por SHA256 en el generador. No se publica arte original. No se ha escrito una ISO completa ni ejecutado PPSSPP ni integrado en el EXE acumulativo. Candidata de revisión visual, no versión definitiva.
