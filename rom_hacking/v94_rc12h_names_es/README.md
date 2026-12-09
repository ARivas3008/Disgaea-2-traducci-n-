# RC12H — composición gráfica nativa de nombres (desarrollo)

Se descarta la imagen generativa anterior. Solo se usan píxeles indexados de name.txp USA recuperado en RC12G y ediciones manuales de p, j, á, ó. No se usa ninguna fuente externa ni escalado de glifos. Se conserva el lienzo 256×256, altura de celda 16, paleta RGBA EN original de 16 entradas, y cabecera JP lineal de 16 bytes. 12 celdas conservadas píxel a píxel desde EN; 10 recompuestas. Se comprobó la decodificación de ambos TXP experimentales y la igualdad de los PNG indexados/RGBA. La paleta japonesa se sustituye por la inglesa en estas candidatas para preservar exactamente el aspecto donante; no se certifica aún su compatibilidad visual en el motor.

## Cotejo editorial

Maestro script/master/GAME_SCRIPT_MASTER.json, entradas de sistema y narrativa (evento 107 y 411 entre otros). Se preserva la distinción japonesa de ロザリー frente a ロザリンド, no la duplicación inglesa.

| Celda (0-based) | JP | EN | ES | Ancho no transparente |
|---:|---|---|---|---:|
| 2 | ロザリー | Rozalin | Rozy | 39 |
| 6 | ママ | Mom | Mamá | 46 |
| 7 | パパ | Dad | Papá | 36 |
| 9 | ディレクター | Director | Directora | 72 |
| 13 | プリニー隊 | Pvt. Prinny | Escuadrón Prinny | 126 |
| 17 | 仮面の男 | Masked Man | Hombre enmascarado | 160 |
| 18 | 仮面の女 | Masked Woman | Mujer enmascarada | 144 |
| 19 | 魔王ゼノン | Overlord Zenon | Rey demonio Zenon | 147 |
| 20 | 魔王ゼノン | Overlord Zenon | Rey demonio Zenon | 147 |
| 21 | サメ | Sammy | Tiburón | 59 |

Tiburón: elección de rótulo breve por el JP サメ; el maestro utiliza Tiburón y Señor Tiburón (evento 411, identificación editorial probable del nombre ID 22). Pendiente revisión del usuario. Flonne se conserva en celda 12. Escuadrón Prinny utiliza espacio interpalabra 2 px sin modificar dimensiones de letras.

## Candidatas

- name_ES_celdas_originales_PREVIEW.txp, SHA256 4049a9a33d15aef73fd424b9bf0a120491c8061484898e7128c49711ad5b6d99: 18/22 celdas en forma española o conservada, cuatro quedan EN porque exceden 128 px.
- name_ES_reorganizado_256.txp, SHA256 412d895ef08de3c374c3a1f574ca813fb6aa25b9a20ed3cb9a857431391f0705: 22/22 rótulos compuestos. Celdas 12–15 pasan a x=128, y=96,112,128,144 respectivamente; celdas 17–20 pasan a rectángulos de ancho 256 en x=0, y=192,208,224,240. El resto conserva sus rectángulos originales. El código genera rects.json para el futuro remapeo del motor. Las dimensiones visibles del glifo no se reducen.
- Ambas de 32848 bytes, cabecera JP sin cambios y paleta EN original. No se publican texturas originales ni ISO en GitHub. Archivos gráficos de trabajo entregados localmente.

No se modifica chapter_overlay.json ni se sustituye la capa provisional de nombres, ni se declara aprobación. Falta resolver coordenadas y dimensiones de renderizado y probar en PPSSPP, incluyendo posibles colisiones con retratos y caja de diálogo, revisión de contornos y glifos reconstruidos. El atlas reorganizado no es directamente instalable con el motor actual. release_allowed=false.
