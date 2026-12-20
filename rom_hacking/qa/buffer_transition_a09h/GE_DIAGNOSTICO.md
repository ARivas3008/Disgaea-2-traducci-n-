# Diagnóstico de transición y cola GE — A09H

## Base de comparación
- A09H reconstruida desde delta acumulativo; SHA-256 3dce3b5841fdcdd56db9d39ac90378cbb615bbfe232b650e4a28fcb2489bc0c6.
- Original JP ULJS00183; SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.
- PPSSPP 1.20.4, OpenGL, resolución interna 1x. Investigación previa: 323 pares FBO/pantalla, coincidencia de framebuffer o siguiente swap; seis lecturas VRAM de 2 MiB por ISO. No se reprodujeron puntos blancos en ese recorrido PMF. Ver /rom_hacking/qa/buffer_transition_a09h.

## Código en ejecución (análisis previo mediante depurador)
Volcado del segmento de instrucciones 0x08804000..0x08964a98 (1 444 504 bytes). Se observaron 1584 palabras de 32 bits cambiadas en 81 funciones entre original y A09H. Las tres sustituciones HLE observadas en la comparación disco/RAM eran comunes a ambas. Las siguientes funciones no cambian entre las ISO:

| Dirección PSP | Función identificada por llamadas | Tamaño |
|---|---|---:|
| 0x08813f7c | bucle principal | 920 |
| 0x088296dc | despachador de escenas | 3204 |
| 0x08835440 | comienzo / limpieza de buffer | 120 |
| 0x088085f0 | rutina de limpieza | 852 |
| 0x08833124 | reinicio de cola | 176 |
| 0x08835614 | comienzo de escena, reinicio de cola (-1) | 72 |
| 0x088331d4 | dibujo por capa | 164 |
| 0x088354b8 | envío de escena | 232 |

Orden en bucle: 0x08814164 (limpieza), 0x0881416c (llamada a 0x0895d0e4), 0x08814188 (despachador condicional), 0x0881420c (envío). También coinciden las 30 funciones llamadoras de importaciones de GE/display/MPEG identificadas.

Hay modificaciones de alto nivel en 0x088acd98 (anchos/posiciones UI), 0x089293d0 (llamadas redirigidas a texto), 0x08890750 (reinicios y salto) y 0x0888ef80 (stride 56→112, reinicios de campos 14452/14564/14676; mismo cambio en A09D y A09F). No se ha demostrado que ninguna sea la causa del sprite del usuario.

## Capturas de órdenes GE (prueba previa)
22 listas por ISO capturadas tras finalización, breakpoint 0x08835504. Bases alternantes 0x0898da00 y 0x089b5a00. Decodificación sigue saltos directos y excluye vértices intercalados.
- 44/44 listas observadas incluyen CLEARMODE 0x701, sprite de limpieza a pantalla completa de 32 vértices y CLEARMODE 0 en offset 424.
- Primeras tres listas posteriores al PMF: sprite texturizado de dos vértices VTYPE 0x800102, rectángulo (310,232)→(452,255) en ambas ISO. No coincide con el sprite superior del usuario.
- Lista 002 comparte primeros 772 bytes con lista 000, en ambas ISO. FIN temprano, longitud solicitada 3404; no se puede considerar el contenido posterior al primer END alcanzable como comandos activos.
- Lista 003: un dibujo sin textura. Listas 004–021: 36 dibujos A09H frente a 24 JP, con distinta presentación de título. No se ha atribuido individualmente cada dibujo adicional.

## Conclusión provisional
No hay evidencia de ausencia de limpieza de framebuffer en las secuencias capturadas. Se debe distinguir: redibujo de sprite después de limpiar, reutilización de textura/cola, transición intencional o defecto de emulación presente en ambas ROM. El fotograma exacto de etapa reportado por el usuario aún debe compararse con original. No se ha generado parche ni modificado assets. No se publican partidas privadas ni binarios del juego.
