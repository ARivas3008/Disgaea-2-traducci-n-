# RC04 beta — Infrautilización horizontal del cuadro de diálogo

Observación del usuario, 2026-12-06. Captura de 479 × 272 px, evento 101, segundo grupo de Adell, después del ajuste proporcional temporal.

- Texto observado: `No hace falta todo esto. / Con que yo encuentre al rey / demonio Zenon, basta.`
- Medición de tinta oscura (máximo RGB < 95, recorte x=40..399): filas 207..221, 225..239, 243..257; intervalos x inclusivos 44..212, 44..233, 44..189; anchuras 169, 190, 146 px.
- Con x=400 como límite de comparación conservador (no certificado como límite del motor), la fila más larga ocupa aproximadamente 53 % del área horizontal medida.
- Causa comprobada en el generador histórico: `probe_doublebyte.wrap(text, cap=27)` sigue usando el número de caracteres, no el avance proporcional; el hook de cursor no redistribuye las líneas ya codificadas.
- Propuesta visual no ejecutada: `No hace falta todo esto. Con que yo encuentre / al rey demonio Zenon, basta.` No cambiar ninguna palabra.
- Criterio de corrección: reutilizar V92-P04 y layout_bounded, calcular anchura con FTD real corregida (15 - byte alto para alias F0), sustituir espacios por controles de salto cuando corresponda, no dejar espacios finales, mantener 3 filas máximas, comprobar límite nativo de bytes incluyendo NUL antes de ampliar el máximo de caracteres.
- Probar primero el registro 920 dentro de un SCRIPTPACK de tamaño y offsets compatibles; no reutilizar el archivo ampliado que provocó errores de memoria. Validar 27/32/36/40 caracteres y más solo si el buffer lo admite, sin truncamiento ni accesos inválidos. Confirmar mediante capturas con el hook activo y posteriormente con el renderer persistente.

Estado: incidencia confirmada, no resuelta; no se ha generado una nueva ISO ni ejecutado una prueba nueva de filas largas.
