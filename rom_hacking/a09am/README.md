> **RETIRADA — NO USAR A09AM.** Regresión de descompresión LZS reproducida en PPSSPP, incluida corrupción de los textos de título. Sustituir tanto xdelta como ZIP de DLC por [A09AN](../a09an/README.md), que contiene la auditoría del descompresor real.

# A09AM — candidata acumulativa experimental

Desde A09AL autenticada; destino ISO japonesa original ULJS00183. No incluye ISO, EDAT ni imágenes comerciales en GitHub. Se mantienen la lógica A09AK y los 66 bytes restaurados del zombi.

- Selector: x de las cuatro etiquetas 314 → 284. Para las tres parejas etiqueta-valor, ancho 150 → 180: el extremo derecho permanece en x=464. Se restaura el rótulo íntegro de la fila 575 en la ISO, ya íntegro en las cinco variantes DLC. Las otras abreviaturas, fuera de esta pantalla, no se tocan.
- Geo panel: en la rama vertical con encabezado «Panel [color]», ancho 189 → 275, ambas rutas nativas. La rama compacta previa de 320 px permanece intacta. La fila 301 mide 229 px con métricas del motor: cabe con márgenes.
- Asamblea: 395 registros 26xxxxx en `talk00.dat`, incluidos registros sin locución. La evidencia enlaza el evento 2614001 al primer marcador 1223 y al japonés que exige mayor posición e influencia del partido fantasma. Las filas siguientes de la captura son literalmente los slots 1224 y 1225 del banco, que pertenecen a otros eventos, no a 2614001 (sus referencias correctas son 7631 y 6382). Las capturas de los slots 1534–1536 y 1544–1546 también siguen índices consecutivos ajenos entre sí. No se ha reproducido dinámicamente el fallo del lector. Se elimina la dependencia de marcadores indirectos en toda esa ruta: filas F0 inline, reflujo por avance nativo conservador y máximo 110 bytes; sin pérdida de palabras ni alteración de controles ajenos a paginación. 504 filas indirectas eliminadas en ISO y 464 por variante DLC. El evento 2679011 confirma en JP que Musō Tōrō carece de voces; su traducción era correcta. No se reescribe por parecer rara.
- DLC: inventario de 18 EDAT, cinco START y dos CUTINPACK. Fuentes, marcos y sys2, effect0 coinciden con ISO; diferencias de bloques residentes son sprites/equipos/iconos; 72 animaciones por CUTINPACK, una variante de retrato; 103 retratos distintos. Se mantienen datos gráficos y otros miembros intactos, incluyendo paletas y sprites. 175 planos residentes decodificados, incluidas tres mini-texturas lineales; 534 planos CUTIN y 103 retratos distintos. Las fuentes conservan glifos japoneses por diseño; effect0 es idéntico a A09AL. No se certifican todas las pantallas en vivo ni cada glifo de los efectos. No se utiliza IA para gráficos.
- Verificación: reconstrucción VCDIFF desde JP completa y comparación contra A09AL + cambios exactos. ZIP prueba CRC, SHA-256 individual de los 18 miembros y descarga privada de ambos artefactos comprobada en Drive. Arranque PPSSPP 1.20.4 confirmado; faltan pruebas visuales específicas en escenas y con DLC activos. No es edición aprobada ni definitiva.

## Reproducir
Crear directorio `work` (desde su padre se ejecutan los comandos). Copiar estos scripts allí junto con `build_a09ak.py` (rom_hacking/a09aj_preventive_audit/a09ak), `audit_charhelp.py` (rom_hacking/a09aj_preventive_audit), `native_b.py` (rom_hacking/a09e), y `fit.py` (rom_hacking/a09f). Instalar Python 3, NumPy, Pillow y compilador C++17. Situar en work `JP.iso`, `A09AL.xdelta`, `Disgaea2_A09AC_DLC_ES_18_EDAT.zip`, `Disgaea2_A09AG_DLC_ES_ACUMULATIVOS_DESDE_A09AC.zip`, archivos de acceso privado del usuario. Ejecutar:

```
python3 work/prepare_a09am.py
g++ -O3 -std=c++17 work/lzs_encode.cpp -o work/lzs_encode
python3 work/build_a09am.py
python3 work/graphics_am.py
python3 work/face_am.py
```

La salida se autentica con `A09AM_QA.json`. Los hashes de entradas se verifican; si no coinciden, detener. No distribuir la ISO reconstruida. Los artefactos se entregaron por Drive privado, con tamaño y SHA-256 comprobados.
