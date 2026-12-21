# A09L — revisión de género y guardado

Base: ISO A09K (SHA-256 a0e17dea2ae0847bd9390469b00b46e9668fa365425bd59cab9058b6e7edfcdd). Fuente acumulativa: ISO japonesa original.

- 24 filas del banco y una línea inline en 38 registros físicos / 20 eventos. Se verificaron los turnos japoneses, no se cambia el tono de habla del director. Las otras concordancias de género se revisaron con búsquedas contextuales (no constituye revisión manual integral de todo el guion).
- 22 cadenas UTF-8 de metadatos de guardado, incluyendo título, capítulos, protagonista, nivel, completadas y tiempo. Algunos encabezados se abreviaron para conservar exactamente su espacio nativo. Los SFO de partidas antiguas mantienen sus textos hasta volver a guardar.
- 79 líneas del maestro editorial (incluye 56 etiquetas de interlocutor) se corrigen de forma reproducible con apply_editorial.py; no se sobrescribe el maestro histórico.
- Todos los offsets, miembros de START, gráficos, PMF, código MIPS y demás archivos permanecen iguales; 51 642 referencias de banco inspeccionadas. Los 18 DLC A09K no necesitan cambios.
- Xdelta validado por reconstrucción completa byte por byte. La prueba de escritura real de una partida nueva y la escena completa en PPSSPP no están certificadas.

Entradas locales: JP.iso en el directorio superior, A09K.iso y ZIP DLC A09K en inputs; ejecutar los scripts desde a09l y conservar módulos auxiliares de a09j/a09e/a09d. No se incluyen ISO, DLC ni recursos del juego en el repositorio.
