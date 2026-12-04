# V92-P03 — Paginación nativa de diálogo (prueba de concepto)

Objetivo solicitado: mostrar el texto completo en varias pantallas, avanzando con el botón de confirmación (○ en la configuración japonesa si así lo interpreta el motor). No modificar propiedades de personajes, estadísticas ni recortar traducciones.

## Evidencia original
En SCRIPTPACK.DAT / talk01_jp.dat, evento 101 (CMP02), los grupos observados contienen instrucciones 01 + bytes de texto CP932 + NUL, seguidas de 02 o 03. El grupo original de Adell en 0x2a2a7 contiene dos líneas y termina en 03. Entre otros grupos de la misma escena aparece 02 seguido de instrucciones de voz/animación. Esto no demuestra todavía que 02 sea por sí solo la espera de confirmación.

## Prueba real (solo diagnóstico del separador, no maquetación final)
Se reemplazaron exactamente 69 bytes del grupo con:
- Página candidata 1: Si tanto necesitas años de vida,
- Página candidata 2: ¿por qué no usas los míos?

Se inserta 02 entre páginas y se conserva 03 final. Se conserva la traducción V90-P09, los códigos privados V91 y un espacio final de relleno invisible previsto en la primera línea para no desplazar offsets. No se tocan las instrucciones externas a ese grupo. Se verificaron localmente los hashes, tamaño de talk01, directorio NISPACK y los otros 33 recursos. Ver QA_PROBE.json. El CLI se publica para reproducir el mismo delta; no se ha ejecutado el CLI completo ni probado PPSSPP.

## Reproducción
Desde raíz del repositorio:
```sh
python rom_hacking/v92_p03/pagination_probe.py SCRIPTPACK.DAT SCRIPTPACK_PRUEBA.DAT
python rom_hacking/v92_p03/pagination_probe.py juego_original.iso juego_prueba.iso --iso
```
Solo acepta el SCRIPTPACK original exacto. No incorpora la fuente V91 al ISO, por lo que se necesita integrarla por separado para visualizar los caracteres privados. No distribuir el ISO ni el SCRIPTPACK completo.

## Criterios pendientes para ampliar
1. Ejecutar la escena en PPSSPP con la fuente V91 aplicada. Confirmar que el avance intermedio es por ○ (o botón configurado), conserva el retrato y el hablante, no dispara otras instrucciones, y que el cierre original se ejecuta solo al finalizar. Si 02 no cumple, trazar el intérprete y usar la instrucción nativa correcta.
2. Medir ancho real y altura de cajas, cortar por palabras y mantener unidades de control/variables indivisibles. No asumir que las líneas editoriales o los nombres de hablante son opcodes. Identificar límites de cada grupo original y sus instrucciones de audio, selección, pausa y animación antes de insertar más páginas. No cambiar los diálogos cortos que caben.
3. Para grupos que aumentan tamaño, reconstruir el formato talk y sus referencias demostradas, luego el contenedor NISPACK. No insertar a ciegas.
4. Distinguir campos fijos: nombres en menús no son diálogos, y 1204 desbordamientos V92-P02 no se resuelven añadiendo 02 al DAT. Para preservar datos, estudiar un almacén externo de texto y su lector; descripciones largas pueden usar un visor paginado si se identifica un punto de enganche, sin modificar confirmación de menús. No implementado.
5. Repetir sobre base, Axel y cinco variantes DLC, con control de hashes y pruebas de entradas/salidas. No declarar completo sin pruebas dinámicas.

La prueba no modifica EBOOT, no certifica que el separador tenga el efecto esperado, ni acredita que el motor acepte más páginas.

## Criterio de maquetación obligatorio — corrección del usuario
La prueba de dos páginas anterior sirve exclusivamente para investigar el separador 02, NO como ejemplo de maquetación final. La frase «Si tanto necesitas años de vida, ¿por qué no usas los míos?» debe ocupar un único cuadro si sus dos líneas caben. No introducir una espera adicional entre ellas.

Para cada unidad de diálogo nativa, medir el ancho en píxeles con las métricas de la fuente española V91 y el ancho útil de la caja concreta; ajustar por palabras sin partir códigos de control ni variables. Aprovechar todas las líneas visibles según la altura real de la caja. Insertar una continuación por confirmación solo cuando la siguiente línea completa ya no quepa. Si una intervención cabe, mantener una sola página; preservar también los avances, pausas, voces, elecciones y cambios de interlocutor que ya exige el guion original. No usar un número fijo de caracteres o líneas sin verificar las dimensiones en el motor. Este criterio se aplica a juego base y DLC. Las dimensiones y la semántica del separador 02 siguen pendientes de certificación en PPSSPP; no se afirma que la paginación nativa definitiva esté implementada.

---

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

## Segunda prueba: paginación por métricas (preferida, aún experimental)

La prueba de 22 caracteres solo sirve de diagnóstico y queda sustituida como criterio de maquetación por esta prueba. Se leen las métricas de fontB.ftd de V91-P01 (SHA-256 del START descomprimido fijado) y se estima el avance como 14 menos el byte alto de la métrica. Esta fórmula concuerda con los anchos de varios glifos inspeccionados, pero el lector del motor y el espacio siguen sin certificarse. El mayor ancho calculado de las líneas JP de los siete grupos es 272 unidades candidatas de píxel, con tres filas observadas en el original. Se usa ese límite provisional, no un ancho de ventana medido en el juego.

Resultado estático real: 7 grupos -> 9 páginas, cinco grupos conservan una sola página, dos requieren una continuación. Se mantienen todos los bytes no textuales y los otros 969 registros TALK y 33 recursos NISPACK. Hashes de la segunda prueba: [QA_PIXEL.json](QA_PIXEL.json). El plan con las métricas y los anchos de cada línea está en [PIXEL_PLAN.json](PIXEL_PLAN.json).

```sh
python rom_hacking/v92_p03/paginate_pixels.py SCRIPTPACK.DAT START_JP_V91_P01.dec SCRIPTPACK_PIXEL_TEST.DAT
```

El CLI exige los archivos originales y los hashes correctos, y reconstruye la prueba. Solo se ejecutó la lógica equivalente localmente, no este CLI completo con los archivos de GitHub. Falta confirmar el ancho y altura reales, la fórmula de avance, el comportamiento de 02, voz/retrato y el botón de confirmación en PPSSPP. El resto del evento y del inventario narrativo no está adaptado. No se deben paginar nombres de menú ni recortar o reformular textos.
