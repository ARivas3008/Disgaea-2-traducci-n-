# A09AN — corrección de regresión LZS de A09AM

**A09AM está retirada como candidata: no usar ni su parche ISO ni su ZIP de DLC.**
A09AN parte de A09AL autenticada, mantiene la lógica del selector A09AK, el texto restaurado del zombi y las correcciones de geometría y TALK de A09AM. No cambia decisiones lingüísticas ni recursos gráficos respecto al contenido pretendido de A09AM.

## Causa y evidencia

Se reprodujo la pantalla de título incorrecta con A09AM en PPSSPP 1.20.4 y se comparó con A09AL (correcta). El compresor recién introducido permitía una coincidencia LZ de longitud superior a su distancia. El decodificador externo interpretaba estas copias superpuestas como repeticiones incrementales; el descompresor nativo no se comportaba así en todos los casos. Al recomprimir el START de A09AL **sin cambiar ningún byte del contenido descomprimido**, el nuevo compresor introdujo 54 discrepancias solo en InProgramTxtDB.dat al leer la RAM del emulador. Algunas correspondían a cadenas sustituidas por ceros. La reproducción de A09AM, el control de recompresión y el control de replay de tokens mostraron que no era una decisión lingüística ni la reordenación del menú. El fallo afectaba potencialmente cualquier miembro del archivo y los DLC reempaquetados con el mismo compresor.

A09AN usa un codificador conservador que limita cada referencia nueva a longitud <= distancia. El origen de cualquier copia precede completamente al destino. Además de validar todos los tokens y verificar los bytes con un decodificador independiente, se valida en el descompresor real del juego.

## QA verificada

- ISO: START completo, 9 818 496 bytes, 21 miembros: igualdad byte por byte entre la salida prevista y la RAM de PPSSPP 1.20.4.
- Tabla nativa de 1105 entradas; las IDs 916, 917, 918 corresponden correctamente a las tres opciones del título. La ID 575 conserva la etiqueta completa. Captura visible de la pantalla de título correcta.
- 18 DLC, cinco variantes únicas de START: los cinco archivos se cargaron mediante el descompresor nativo del juego sustituyendo START en ISO privadas de diagnóstico. Cada resultado en RAM es byte-exacto; se compararon 52 156 624 bytes de las cinco variantes (ver JSON).
- Las cinco variantes y los 18 EDAT se verificaron byte a byte también en el ZIP final; todos los miembros ajenos a TALK se conservan frente a A09AG. Todos los miembros fuera de START son idénticos a A09AG, incluidos gráficos y audio.
- Las tablas y atlas descomprimidos son exactamente los que A09AM pretendía introducir. Se conserva el paso de los rótulos a x=284 y el cuadro Geo a 275 px. Solo la compresión es diferente frente al contenido pretendido de A09AM.
- Xdelta acumulativo de la ISO japonesa original ULJS00183, tamaño y SHA-256 verificados desde Drive privado. Los 18 DLC se sustituyen como conjunto. No se distribuye ISO ni recursos de origen por GitHub.

**Límite:** el diagnóstico nativo de DLC no activa cada personaje/DLC por su evento real. Aún faltan pruebas visuales de sus escenas y de las seis capturas de la Asamblea/selector/Geo; no se afirma certificación de jugabilidad total. El título sí pasó la prueba visual.

## Reproducibilidad

Seguir las instrucciones de ../a09am/README.md para recuperar A09AL exacta y A09AG DLC desde los insumos privados. Copiar los scripts A09AN al mismo directorio work; disponer de build_a09ak.py, audit_charhelp.py, native_b.py, fit.py, test_asm.py. Desde el directorio padre:
```sh
python3 work/prepare_a09am.py
g++ -O3 -std=c++17 work/lzs_encode_compat.cpp -o work/lzs_encode_compat
python3 work/build_a09an.py
python3 work/verify_a09an.py
```
verify_a09an.py compara con A09AM reconstruida privadamente por el generador anterior. La verificación nativa de DLC usa PPSSPP 1.20.4 Linux extraído del insumo proporcionado a work/emulator/squashfs-root y los tres componentes de diagnóstico en work/runtime (launch.sh, qa_hook.c, verify_dlc_native.py). Compilar el hook: gcc -shared -fPIC -O2 work/runtime/qa_hook.c -o work/runtime/qa_hook.so -ldl. Ejecutar python3 work/runtime/verify_dlc_native.py. El script borra las ISO de diagnóstico generadas; no se publican los recursos, datos RAM ni imágenes comerciales.
