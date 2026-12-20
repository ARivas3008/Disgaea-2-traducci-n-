# A09I experimental acumulativa — corrección de fundido y comparación JP

## Implementación

A09H acumulativa reconstruida desde la ISO japonesa ULJS00183 1.02. Se modifica exclusivamente EBOOT.BIN: 2 bytes de cabecera ELF (número de segmentos), 8 bytes en 0x08835504 antes de writeback de caché y envío GE, y un intervalo de 936 bytes de cabeceras/espacio anteriormente vacío (nuevo segmento RX de 776 bytes en 0x08d40800). El nuevo segmento se ubica en un hueco entre LOAD existentes, no aumenta el límite superior de imagen. El trampolín conserva registros temporales y restaura instrucciones desplazadas. El código solo inspecciona los dos buffers de lista conocidos, longitud alineada y acotada, final FINISH/END y último PRIM. Verifica los 14 comandos de la firma, VADDR y posiciones de 4 vértices [0,0]..[480,272], Z=65535, textura apagada, RGB negro, alfa 254. Exige previamente TEXFILTER 0xc6000101 y ZTESTENABLE 1. Sustituye las dos órdenes TEXFILTER redundantes por ZTESTENABLE 0x23000000 y 0x23000001, antes/después del quad respectivamente. No realiza un borrado general de VRAM. En caso de discordancia, no escribe nada.

## Verificación dinámica

PPSSPP 2.0.1 OpenGL resolución interna 1x, AppImage oficial SHA-256 410bb04b598ff084a469d9cd77885c1c03f190510e9b6875e6a4d9fecc534a78. Se usaron dos perfiles independientes en intérprete, misma partida instantánea privada del usuario. Para la prueba A09I se adaptó una copia privada de ese estado solo en 8 + 776 bytes de RAM porque la carga de un estado anterior restaura también el ejecutable. No se suministra ni publica el estado. No se utilizaron escrituras del depurador en esta prueba: la nueva rutina de MIPS fue la que convirtió las órdenes. Se inspeccionaron las listas en 0x0883550c después de retornar del trampolín.

| Resultado | A09H | A09I |
|---|---:|---:|
| Listas capturadas | 105 | 105 |
| Listas de negro alfa 254, índices 46–76 | 31 | 31 |
| FBO con algún RGB >35 | 6/31 | 0/31 |
| FBO con máximo RGB=1 | 23/31 | 30/31 |
| Máximo RGB de las 31 muestras | 253 | 7 |

La primera muestra en ambos perfiles corresponde al fade anterior (máximo RGB 7). En A09I las 30 siguientes tienen máximo 1. Ambos llegan al selector de mapas. Se reprodujeron en A09H los mismos 6 defectos y cuentas de píxeles del informe anterior. En un arranque independiente de A09I sin save state (configuración estándar de CPU), se verificó mediante lectura de RAM que el salto y los 776 bytes del nuevo segmento estaban cargados exactamente desde la ISO. Se saltó MOV00.PMF en reproducción; el título localizado apareció y no se observaron residuos en los fotogramas negros capturados.

## Contraste con la japonesa

En el nuevo ensayo PPSSPP 2.0.1, ISO original JP arrancada sin estado instantáneo, PMF MOV00 saltado tras >15 lecturas del archivo. Se muestreó VRAM (2 MiB) antes y diez veces después. En la primera lectura posterior cambiaron 594610 bytes; en la siguiente 641736 (respecto a la muestra durante video). En las siguientes ocho lecturas el contenido fue idéntico a la segunda. Quedaron 929377 bytes no nulos; el motor **no borra toda VRAM** para cambiar a la pantalla principal. La pantalla dio 12 swaps negros consecutivos y 1 negro posterior sin puntos brillantes; A09I 14 consecutivos y 1 posterior. Son capturas de pantalla, no se equipara VRAM con FBO host; el negro de presentación puede corresponder a ausencia de FBO activo o a siguiente swap. Diferencia temporal pequeña esperable por CPU/distinto instante del salto. No se observó ningún fotograma de esta ventana con 1–99 píxeles RGB>35. No se prueba causalidad común para los puntos blancos al saltar PMF.

Referencia anterior con ISO JP original en PPSSPP 1.20.4 (STAGE_RESET.md del mismo árbol): entrando a tercera etapa hubo 5 pantallas RGB0 y 4 muestras FBO RGB0 (una no disponible); 21 rangos leídos idénticos a A09H. Al salir de batalla a título, negro de pantalla y FBO RGB0; 13/15 lecturas iguales, las otras 2 de TXPPACK.DAT localizado. GE_DIAGNOSTICO.md: en el salto de PMF en ambas ROM, 44/44 listas tenían CLEARMODE 0x701/0 y geometría de limpieza; la primera carga contiene el mismo sprite de carga legítimo. Estas son rutas normales, no el mismo diálogo de primera visita del estado privado; no se pudo reproducir en JP original ese estado exacto sin contaminar la comparación con RAM parcheada. A09I se limita a la firma causal validada; no se asevera corrección de todos los posibles puntos en otros caminos ni en hardware PSP.

## Entrega y alcance

Delta VCDIFF acumulativo para ISO JP SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. Reconstrucción del delta desde cero y comparación byte a byte con A09I probada. A09I ISO SHA-256 4b5ac1c0a374ab84a6c29b7c3aa0086fc8d5d9fec2031c528cc33c4925c27559. Xdelta SHA-256 8971ec0c4a0ab829f32cfa88f680ad68869cdbdfdb0a2e98c4e4ee7d59cadf77 (87172408 bytes). Se conserva todo A09H fuera de los tres intervalos de EBOOT.BIN. No se modificaron PMF, TXP, datos DLC, paletas, texturas manuales o guardados normales, por lo que no se requiere un nuevo paquete DLC por esta corrección. No se publica ROM ni ningún recurso del juego. Cargar una partida normal en lugar de estado instantáneo antiguo para activar el ejecutable nuevo.

Reproducción: `python reproduce_a09i.py JP.iso A09H.xdelta` en directorio privado, con los scripts de esta carpeta. Los resultados numéricos se incluyen en transition_results.json. La evidencia base del experimento de profundidad se encuentra en la carpeta precedente save_state_201.
