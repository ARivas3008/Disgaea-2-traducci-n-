# A09B — corrección acumulativa de geometría y recursos
Base A09A; aplicar el delta a la ISO japonesa original (SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55), no a otra ISO parcheada.

## Correcciones verificadas estáticamente
- TOTAL: el dibujante 088333d8 recibía t2 = a2 = 102, por alias de altura y posición. Se independiza H=24 px. Las UV siguen 0,36,120,18. DAÑO conserva el atlas aprobado: letras 14 px de altura + tilde 4 px, misma paleta, ancho y coordenadas de recorte. ATAQUES permanece idéntico. COMBO, DAÑO TOTAL y ATAQUES usan la misma columna numérica 50/49 px más a la izquierda, con el primer dígito en X=205; no se alteran los valores ni el ritmo.
- state2.txp: dos contadores independientes. COLOR (original JP, superior izquierdo) y CADENA (arte aprobado reubicado, inferior derecho); mismo recorte de 112×40, CLUT 6 y transformaciones originales, alturas del rótulo equivalentes.
- Mundo de los Objetos: dos variantes (2 y 4 filas) de 151 a 201 px, centradas; x 164→140; rótulos y cursor x 172→148. No se recortan las traducciones.
- Asamblea Oscura: el rótulo inferior usa el sufijo existente «aprobación», el valor porcentual sigue alineado a la derecha, sin modificar el índice de la base de datos. Se condensan 81 títulos mediante el banco español y 25 títulos directos de WISH2; descripciones, costes e identificadores intactos. Se comprueban los 81 títulos normales y 62 especiales usando la tabla nativa de avance máximo sin restar kerning. Todos quedan ≤209 px (reserva de 45 px para cifras y separación). 
- Atlas846: «NIVEL ↑», «SIN DATOS», «¡MIRA!», «¿AYUDA?». Se conservan las dimensiones, UV individuales y paletas. START vuelve a ocupar exactamente 4,878,305 bytes; replay de tokens + optimización exacta de ventanas (sólo si es necesario), decodificación comparada byte a byte.
- 17 instrucciones MIPS verificadas, sin añadir bucles ni llamadas por cuadro. Los 9 PMF y las demás modificaciones de A09A quedan fuera de los intervalos modificados y son idénticos a A09A.

## Limitaciones
Esta es una corrección experimental. El análisis estático no demuestra todas las escenas ni rendimiento Android. El valor máximo de los números de combate debe probarse con partidas avanzadas. Aprobación se presenta en minúscula al reutilizar la cadena original, lo que evita alterar la tabla de índices. Las propuestas se condensaron para mantener el coste y los demás cuadros en sus sitios. No se declara la traducción de todo el catálogo. Véase PENDIENTES.tsv: firmas, caligrafía integrada en ilustraciones, señales lejanas y pictogramas no se modificaron sin transcripción/contexto inequívocos (varios también se conservan en la referencia inglesa). La revisión de errores similares se limita a los consumidores identificados, no a cada escena del juego.

## Reproducción (sin ISO ni recursos comerciales en el ZIP)
Python 3, numpy, Pillow, scipy, g++, fuentes NimbusSansNarrow-Bold, NimbusRoman-Bold y DejaVuSans-Bold.
```
g++ -O3 exact_lzs.cpp -o exact_lzs
python edits_b.py /ruta/A09A.iso /ruta/JP.iso
python finalize_start.py
python build_b.py /ruta/A09A.xdelta /ruta/JP.iso /ruta/A09A.iso A09B.xdelta A09B.iso
python qa_b.py /ruta/A09A.iso A09B.iso
```
Las cuatro salidas binarias intermedias fueron reproducidas independientemente, byte por byte. El delta reconstruye el destino con SHA-256 ffed31f8f4fcca3a75f2edae718c94d3bf9235f1dcb4ff7fe07cff0158d6e421.

## Validación PPSSPP complementaria
La ISO entregable arrancó y reprodujo la introducción subtitulada incluida su parte musical; la captura 0133 muestra un fotograma de esa parte. La ejecución cronometrada no llegó al menú en esa configuración de renderizado por software. Para verificar específicamente START y el ejecutable, se produjo una ISO **de prueba local no entregada**, únicamente sustituyendo MOV00 por un PMF válido más corto y su tamaño ISO. Los archivos START y EBOOT eran exactamente los del destino A09B. En PPSSPP 1.20.4 llegó al menú con Empezar / Continuar / Opciones correctos (captura 0026), sin reproducir la regresión de A09A. Esto no es una prueba de la duración completa del vídeo en el destino ni de las pantallas de combate/Asamblea. El MOV00 de la ISO entregable permanece íntegro e idéntico a A09A.
