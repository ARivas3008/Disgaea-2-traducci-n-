# V2 — CADENA DE COLOR, contorno y espaciado

Se mantiene como base el PNG manual de blob eae2373d332d8de889a61e20fd7df72d6606a8e5. La candidata multicolor V1 (db22bc14963856a5d32b91faf724d9929b3d52bb) queda como historial rechazado visualmente. V2 extrae los rellenos de C, A, N, O, L, R de los píxeles originales, construye D/E a partir de O/L y sus trazos, ajusta el ancho por vecino más próximo y aplica un único contorno oscuro de un píxel con sombra direccional localizada. Los colores se toman de los 15 RGBA existentes en el rectángulo original, incluida transparencia; no se introducen colores nuevos ni IA generativa. Se conserva la separación física en dos zonas de 128 px de ancho: los rellenos de CADENA ocupan x=260–381 y los de DE COLOR x=386–507, con cuatro columnas entre rellenos. Separación interna nominal de dos píxeles y cinco entre DE y COLOR. D/E, compresión horizontal y contorno son decisiones editoriales para aprobación, no glifos originales idénticos.

## Artefactos
- PNG completo: rom_hacking/p14_manual/pendiente/p006_state2_ES_multicolor_v2.png, blob acf2d37726bf81fe5e5ac43e4e1094e9aa17d3ab.
- Recorte: CADENA_DE_COLOR_multicolor_v2.png, blob 0c4f808f37670e40b8e3ef04e3b48abfcf767fb5.
- Guía comparativa: GUIA_COMPARATIVA_V2.png, blob ec725a8e8204bb5290d1432706e674eaa0a80c29, filas de arriba abajo original, V1, V2; ampliación x3 sin interpolación.
- Código reproducible: png_native.js y pulir_multicolor_v2.js.

## QA
512×256. 6337 píxeles RGBA distintos frente al PNG manual original, todos dentro de [256,218,512,256); cero cambios fuera. Se decodificaron los tres PNG después de codificación y se volvieron a descargar del repositorio: todos los píxeles coinciden con los resultados calculados. Commit de artefactos 3c89b15d38ab6ab25bf31f2c49960f39f3761fcd. El archivo manual y V1 permanecen intactos. No se verificó la interpretación UV del motor, la selección CLUT en PPSSPP ni la reinserción TXP/ISO. Pendiente aprobación visual; no integrado.
