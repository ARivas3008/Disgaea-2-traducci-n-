# V92-P04 — Aprovechamiento completo del cuadro de diálogo

Continúa V92-P03 sin rediseñar la fuente ni cambiar la traducción. Utiliza el mismo modelo provisional de FontB (272 px, tres filas, avance 14 menos byte alto de FTD), NO dimensiones certificadas del juego. La diferencia es que el espacio ASCII entre dos palabras, si coincide con el salto de línea visual, se representa por el propio salto. Se verifica la recuperación exacta de las palabras al unir las líneas con espacios. No se añaden espacios invisibles al final de líneas ni se crea una página por una sola línea que aún cabe.

## Prueba nativa local
Cinco grupos de tres turnos completos (Papá, Taro, Adell) del evento 101. Cada grupo conserva su terminador original y requiere una sola página bajo el modelo. La frase larga de Papá ocupa tres líneas de 269, 261 y 198 px, no una segunda página de una palabra. Se reconstruyeron los offsets de los 970 registros TALK y el NISPACK de 34 recursos: 969 registros y 33 recursos ajenos permanecen idénticos. La reversión de cada delta recuperó el registro original completo. Se cotejaron los tres turnos con el maestro JP/ES. El ensayo local se hizo con una implementación equivalente sobre la ISO original; el CLI publicado todavía no se ejecutó de extremo a extremo.

La prueba antigua de 69 bytes en QA_PROBE.json de V92-P03 tenía una transcripción hexadecimal incompleta (67 bytes); no reutilizar ese delta sin corregirlo. Este módulo usa la secuencia JP completa desde el maestro y offsets del recurso original comprobado, sin ese error.

## Reproducción desde el repositorio
```sh
python rom_hacking/v92_p04/apply_layout.py SCRIPTPACK.DAT START_JP_V91_P01.dec SCRIPTPACK_PRUEBA_P04.DAT
```
Solo acepta los originales con hashes fijados. No combina automáticamente los siete grupos de P03 con los cinco de P04; son ensayos independientes sobre el mismo registro. No modifica ISO ni instala DLC. No se distribuyen los binarios originales.

## Pendiente
Medir el cuadro real y confirmar el avance con ○ en PPSSPP; integrar los ensayos en un plan acumulativo, resolver grupos con variables de ancho dinámico, conservar controles de voz y acción, extender a los 1.704 bloques. Esta prueba no resuelve los campos fijos de menús ni certifica la traducción completa.
