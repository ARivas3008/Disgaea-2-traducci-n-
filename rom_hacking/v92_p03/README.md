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
