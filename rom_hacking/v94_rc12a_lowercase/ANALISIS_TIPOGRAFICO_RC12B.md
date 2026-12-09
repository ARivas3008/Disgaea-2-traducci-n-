# RC12B — Análisis de lettering del prólogo original
Lectura de las dos ISO y de la PNG RGBA inglesa original (512×256, SHA256 910802df6365159e2139d9774c67d9016e649b80dad5b74315c97ca433388fcc). Miembros anm7101.dat validados por SHA256: EN 7210c9a81a6e5c2a142f30229b3b02bc62ee14abf5eb71c6c1cf2c2bcf1aa8eb, JP dbb667917ce652a043b2e36035014400cd9037b8ad40abbbd6e88b5183614bc2. Plano 1, 4bpp, PSP swizzled. Se inspeccionó el primer banco de 16 índices (tabla CLUT total de 256 entradas). Las otras variantes CLUT y su uso dinámico no se certifican.

## CLUT exacta
Índice | EN RGB/alpha | JP RGB/alpha
---|---|---
0 | 000000/0 | 000000/0
1 | 000008/16 | 000008/16
2 | 000008/52 | 000008/46
3 | 000008/86 | 000008/78
4 | 000008/124 | 000008/110
5 | 000008/155 | 000008/131
6 | 010101/179 | 000008/155
7 | 2D2D2D/191 | 010101/179
8 | 484848/199 | 2A2A2A/191
9 | 5E5E5E/205 | 434343/199
10 | 757575/213 | 585858/207
11 | 898989/223 | 6D6D6D/213
12 | A5A5A5/233 | 808080/223
13 | B9B9B9/243 | 999999/233
14 | C8C8C8/249 | ABABAB/243
15 | D2D2D2/255 | C2C2C2/255

EN histograma índices: [79037,794,1724,1480,1713,1049,22148,1204,1357,966,1837,1063,2213,1171,744,12572]. La sombra azul-negra semitransparente (1–5), contorno casi negro (6), transición gris (7–14) y núcleo gris claro opaco (15) no deben sustituirse por un contorno binario. Corte horizontal nativo de l del título, EN y=10, x=346..358 inclusive: [2,6,6,8,15,15,15,15,8,6,6,2,0]. Núcleo 4 px, borde oscuro 2 px por lado en ese corte, transición gris 1 px por lado. No se demuestra la herramienta original de rasterización. Aspecto de antialiasing indexado, contorno y halo, no evidencia concluyente de dithering deliberado. Para conversiones, distancia en RGBA premultiplicado del banco EN al JP produce LUT [0,1,2,3,5,6,7,8,9,10,11,12,13,14,15,15]; esta es una aproximación y fusiona 14/15. Evaluar otras CLUT o conservar la CLUT EN solo previa auditoría de las referencias; no modificar paletas automáticamente.

## Métricas geométricas
Umbral de cuerpo EN índice >=7 (excluye sombra y borde negro). Cajas de tinta en px, no avances de fuente: título T 20×18, h 15×18, e 16×14, N 18×18, t 16×17, w 20×14, o 16×14, r 12–13×14, l 6×18, d 18×18, punto 5×5. Muestras del cuerpo: A 19×16, l 5×16, a 14×13, w 17×13, d 15×16, i 4×18, e 13×13, g 14×18, p 13×17, y 12×18. Altura de x del cuerpo medida 13 px en esas muestras; ascendentes 16, descendentes 17–18 incluyendo cuerpo. No confundir con cajas de línea completas ni métricas de avance. Las siete líneas inglesas (y inicio, y final exclusivo, ancho de tinta): (8,26,292), (33,51,497), (70,90,503), (107,130,472), (148,164,396), (185,206,398), (226,247,262). En título separación entre cajas de tinta de letras usual 2–3 px y entre T h e y N 14 px. Cuerpo más compacto, huecos de palabra varían y algunos glifos vecinos se tocan al umbral. l título: núcleo índice >=10 en mismas cuatro columnas x350..353, y9..24; asta vertical sin inclinación general. No inferir una rotación global a partir de diagonales particulares.

## Interpretación estilística y propuesta
Sans serif display redondeada, pesada, informal, de aire manuscrito; no serif, no cursiva, no monoespaciada. VAG Rounded y Comic Sans Bold son comparaciones de familia y carácter, no identificación de fuente ni autorización de sustitución. Formas curvas y terminales suaves, altura de x alta, proporciones variables, ojo y contraformas amplios. Mantener máscaras originales, no generar letras a partir de simples bloques rectangulares. Reconstruir q desde cuenco y asta descendente de donantes, z desde diagonales y terminaciones; mayúsculas E/U/Y a partir de geometría de mayúsculas reales; acentos agudos con contorno y rampa coherentes. Texto español histórico requiere á, í, ó, q, z y E/U/Y, no j ni necesariamente é/ú (inventario futuro). Preservar línea base y tamaño título/cuerpo por separado; medir avance, colisiones y ancho de cada línea antes de remuestrear. Si no cabe, evaluar espaciado o anchura controlada sin cambiar texto ni layout/animación. Ninguna fuente externa se empleó. Solo análisis; no hay atlas nuevo, reinserción, cambios al guion, EXE ni validación PPSSPP.
