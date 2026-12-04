# V92-P03 — Continuaciones nativas en el cuadro de diálogo

## Objetivo
Conservar íntegramente V90-P09 (master V91-P02) y añadir páginas al cuadro original en vez de abreviar el español. El cambio solo afecta a la presentación textual y a los offsets necesarios para reubicar los registros. No modifica combate, eventos, voces, expresiones, animaciones ni EBOOT.

## Evidencia estática
En el SCRIPTPACK recuperado hay 10.705 coincidencias candidatas del patrón 01 + texto JP CP932 + 00 02 01 (patrón observado por búsqueda, no desensamblado de su intérprete). En el evento 101, registro 920 de talk01_jp.dat, 01 precede cada cadena terminada en NUL y 02 aparece entre grupos de texto, incluido el patrón de continuación sin instrucciones intermedias. Se conserva el 02 o 03 que sigue a cada grupo original, y se añade 02 únicamente entre las nuevas páginas del mismo grupo. No se duplican llamadas 0B ni otras instrucciones.

Prueba real estática: dos primeras intervenciones (Adell y Mamá), siete grupos originales convertidos en catorce páginas. Se conserva cada palabra y espacio, uniendo con espacio los saltos editoriales de cada grupo. El máximo provisional es 22 caracteres por línea y tres líneas por página, no una medición definitiva en píxeles. Se reconstruyeron 970 registros TALK conservando los otros 969 exactamente y el NISPACK con alineación de 2048, conservando otros 33 recursos y metadatos. La reversión de los siete cambios reconstruyó el registro original byte a byte. El resto del evento permanece japonés.

- PAGE_PLAN.json: correspondencia exacta de los siete grupos del maestro y páginas.
- QA_PAGINATION.json: hashes del original y salida realmente construidos localmente, recuentos y limitaciones.
- paginate_native.py: reproductor independiente que verifica los hashes y el texto maestro; no ejecutado de extremo a extremo en esta sesión con todos los archivos del repositorio (se ejecutó la lógica equivalente sobre el binario original local).

## Reproducción
Desde la raíz del repositorio:
```sh
python rom_hacking/v92_p03/paginate_native.py SCRIPTPACK.DAT SCRIPTPACK_PAGINATION_TEST.DAT
```
Se necesita el SCRIPTPACK original japonés con SHA-256 indicado en QA_PAGINATION.json y el master y manifiesto de fuente fijados. La salida es un recurso local experimental; no distribuimos el SCRIPTPACK original ni el parche completo del juego.

## Límites
No se ha ejecutado PPSSPP: el ZIP local de la ISO está truncado, aunque los recursos recuperados coinciden con sus hashes originales. Falta certificar que 02 espera el botón círculo, que la fuente V91 funciona, que se conserva la ventana y que el texto no rebasa sus límites en píxeles. Los 1.704 bloques necesitan una correspondencia verificada de cada grupo editorial con el comando nativo; no se aplica este patrón masivamente sin esa correspondencia. Los campos fijos de sistema requieren resolver almacenamiento o lectores, no solo paginación visual. No hay modificaciones de la ISO ni cambios editoriales.
