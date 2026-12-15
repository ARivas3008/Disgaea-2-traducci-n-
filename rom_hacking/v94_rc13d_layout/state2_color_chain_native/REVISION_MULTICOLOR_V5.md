# V5 — restauración de la pata izquierda de A

El usuario aceptó visualmente la composición de proporciones nativas V4 salvo la pata izquierda de la A. V5 recupera esa zona en ambas A a partir de los píxeles de CHAIN (filas locales 27–36), con reparación localizada del borde compartido con H usando colores de la paleta nativa. La celda A aumenta de 23 a 27 px. No se redibujan los restantes glifos de la guía nativa ni COLOR; se recolocan por el aumento de anchura. Se conserva la altura y los 15 colores del original. No se usa IA generativa.

- ROTULO_ANCHO_NATIVO_V5.png: 332×38, sin compresión horizontal.
- GUIA_ANCHO_NATIVO_V5.png: ampliación ×3, 996×114.
- p006_state2_ES_multicolor_v5.png: 512×256, alternativa ajustada a dos celdas de 128 px, con compresión horizontal de CADENA DE; COLOR conserva los 4864 píxeles de su celda original. No equivale a la composición de ancho nativo.
- CADENA_DE_COLOR_multicolor_v5.png: recorte de la alternativa ajustada, 256×38.

QA: 6234 píxeles distintos dentro del rectángulo [256,218,512,256), cero cambios fuera respecto al PNG manual original. Los cuatro PNG se decodificaron y comprobaron píxel por píxel tras descargar de GitHub. Commit 44144acd862fd424c807f01ce7ade36275bd1e88. Código pulir_multicolor_v5.js. La versión de ancho nativo excede los 256 px disponibles y exige resolver la asignación de espacio y UV antes de poder integrarla sin compresión. Pendiente comprobar la reparación visual y el motor en PPSSPP; no se modificó ninguna ISO ni se certifica reinserción.