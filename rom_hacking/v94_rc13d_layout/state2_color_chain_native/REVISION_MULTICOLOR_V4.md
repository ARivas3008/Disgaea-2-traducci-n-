# V4 — conservación del bisel, relleno y contraste nativos

Fuente manual exacta: blob eae2373d332d8de889a61e20fd7df72d6606a8e5. C, A, N se separan del CHAIN original mediante cortes por fila que minimizan cruces del relleno; no se reconstruye su contorno. D usa barra superior de R, asta de L y cuenco de O; E usa L con terminales obtenidos de R y H, manteniendo los tonos por fila. Solo D/E requieren reconstrucción y reparación localizada; son aproximaciones editoriales, no glifos originales. COLOR se copia íntegramente sin escalado de [256,218,384,256) a [384,218,512,256), comprobados los 4864 píxeles RGBA. No se genera arte por IA.

Dimensiones de glifos sin compresión (ancho, y inicial, y final incluidos): {"C":[22,2,36],"A":[23,2,36],"N":[27,1,36],"I":[14,2,36],"L":[19,1,35],"O":[25,1,36],"R":[26,1,35],"H":[32,2,36],"D":[25,1,36],"E":[22,1,35]}.
Guía nativa de 324×38, ampliada x3 sin interpolación. Para encajar en dos celdas de 128 píxeles sin ampliar atlas, CADENA DE pasa de anchos 22, 23, 25, 22, 27, 23, 25, 22 a 15, 15, 16, 14, 17, 14, 16, 14 por vecino más próximo; el alto de todos los glifos se conserva. Es una reducción horizontal inevitable en esta distribución, no una igualdad de ancho de todos los glifos. COLOR mantiene dimensiones exactas. Para conservar anchuras nativas completas habría que cambiar el espacio de render/UV y verificar el motor. La disposición y los glifos nuevos quedan pendientes de aprobación.

QA: 512×256, 6255 píxeles distintos únicamente dentro de [256,218,512,256), cero fuera; solo colores del rectángulo original. PNG y guías decodificados tras codificación y comprobados después de publicar. V1–V3 y fuente manual conservadas. Sin reinserción TXP/ISO, ni QA PPSSPP.
- rom_hacking/p14_manual/pendiente/p006_state2_ES_multicolor_v4.png : 5e316fed51852a6e04f991830904848f729679a3
- rom_hacking/v94_rc13d_layout/state2_color_chain_native/CADENA_DE_COLOR_multicolor_v4.png : a1f3202a951652aecf595d5018bb87d0bd311079
- rom_hacking/v94_rc13d_layout/state2_color_chain_native/DETALLE_V4_4X.png : 017bffcab6405939228efc2e7cfc01c417b48e89
- rom_hacking/v94_rc13d_layout/state2_color_chain_native/GUIA_ANCHO_NATIVO_V4.png : d44f841072564a01f06ffa6ddfd0e33e7553004d
