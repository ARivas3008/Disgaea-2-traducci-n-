# A08X: recortes por recurso y orden de los indicadores de combate

Base A08W, hash de ISO c4e5c4b5e5682e761f63d0a07765b604a386466760565479496a14f869d4b906. No se vuelve a generar arte: se conservan los glifos nativos y la imagen manual aprobada. En A08W se había copiado la franja COMBO TOTAL como bloque y el motor recortaba dos palabras independientes, causando texto fragmentado.

## Verificación de las coordenadas de ejecución

El cargador en 08829304–08829320 carga sys5.txp y almacena su descriptor en 08cd6e38. Las llamadas al dibujante 088333d8 usan a2/a3 para X/Y, t1/t2 para ancho/alto en pantalla, t3 para U, stack +0/+4/+8 para V, ancho UV y alto UV. El dibujante construye los vértices y no usa el ancho visible de todas las palabras como una sola textura.

| Llamada | Rótulo | UV original (u,v,ancho,alto) | Destino original (x,y,ancho,alto) | Destino A08X |
|---|---|---|---|---|
| 088d60a8 | COMBO | 120,36,136,18 | 26,210,102,24 | igual |
| 088d6140 | TOTAL | 0,36,120,18 | 24,236,90,24 | 102,236,90,24 |
| 088d6190 | DAÑO | 0,54,160,18 | 114,236,120,24 | 24,236,78,24; UV ancho 104 |
| 088d62cc | ATAQUES | 60,18,196,18 | X26, Y dinámico, W132 H24 | sin cambio |
| 08907c48 | dm | 158,64,44,32 (alto argumento t2) | sin cambio | sin cambio |

Se confirmó por comparación de píxeles que las palabras TOTAL y COMBO del atlas aprobado eran los mismos glifos originales, desplazados de lugar. Por tanto se restituyen byte por byte los índices de sus franjas nativas, sin alterar los glifos ni la CLUT. El DAÑO aprobado de A08W cabe entero en su UV de 104×18; se deja intacta su forma. Se elige alinear la etiqueta DAÑO TOTAL con COMBO a la izquierda, manteniendo el valor numérico y el resto de UI en su sitio. Se modifican cuatro inmediatos MIPS exclusivamente, sin tocar ramas, bucles, llamadas, animación, paleta ni FPS. Las previsualizaciones reproducen UV y geometría estáticos, no son capturas PPSSPP.

## Cadena de color, state2.txp

El cargador 08829344–08829360 establece 08cd6ee0. Los dos dibujos en 088daed4 y 088daf28 usan CLUT 6 y rectángulos 261,216,112,40 y 400,216,112,40. A08W tenía tres píxeles visibles en x260 de CADENA, fuera del primer UV; desplazamiento exacto 2 píxeles de los índices de CADENA hacia la derecha, completamente dentro de la región. DE COLOR y las otras regiones/paletas no cambian. No se cambia su disposición narrativa ni tiempo/animación.

## Otros assets

Se cotejaron fuera del emulador sys2.txp (botones/estadísticas/SALTAR), item.txp (BONIF./SOL) y number.txp (abreviaturas y votación) y se mantienen los recortes nativos visibles. No se ha demostrado exhaustivamente cada consumidor de estos tres ni de todos los ANM; no se afirma una verificación de todos los sprites. Carteles ANM 9001, fondos y PMF permanecen idénticos a A08W.

## QA binaria

START_VM reensamblado, 28 de 30 miembros sin cambios; tamaño 1393502 de 1409024. Cambian solo state2.txp, sys5.txp y cuatro instrucciones EBOOT. Se actualizaron ambos tamaños ISO9660. Reconstrucción acumulativa desde ISO JP validada: fuera de esos dos recursos ISO y los cuatro inmediatos, todo coincide con A08W. El vídeo de introducción y carteles de combate permanecen iguales. El delta es acumulativo. Pendiente prueba real en PPSSPP y comprobación FPS; no se certifica una nueva prueba in-game.

## Reproducción

Python 3 + numpy + Pillow. Con la ISO original japonesa y el parche A08W previamente entregado:
1. python reconstruct.py original.iso A08W.xdelta A08W.iso
2. python build_x.py A08W.xdelta original.iso A08W.iso A08X.xdelta A08X.iso
SHA de ambos resultados en report_x.json.

## Entrega de proyecto
Xdelta acumulativo https://chatgpt.com/library?file_id=libfile_c4430f40a33c8191af4803c18160ba86&account_id=personal
Fuentes https://chatgpt.com/library?file_id=libfile_329a1ac9c7c08191a799943b891fa6f3&account_id=personal
Comparación UV https://chatgpt.com/library?file_id=libfile_d42e3f6a00088191ba0fea97b15f03c8&account_id=personal
