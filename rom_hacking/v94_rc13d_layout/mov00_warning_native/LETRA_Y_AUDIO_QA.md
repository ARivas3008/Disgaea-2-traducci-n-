# MOV00 — traducción de la letra aportada por el usuario

Fecha: 2026-12-14. Base: dos capturas de PetitLyrics aportadas por el usuario (1000033849.jpg y 1000033850.jpg). 34 líneas cantadas visibles, sin duplicar el solapamiento entre capturas y omitiendo las marcas instrumentales. Se tradujo directamente del japonés, sin recurrir al texto de una traducción inglesa. TSV JP/ES con IDs L01–L34, tres secciones y saltos de línea propuestos para PSP (separador " / "). Las 34 traducciones caben en una o dos líneas a 18 px; ancho máximo medido 424.06 px, menor que el límite de 448 px del motor. Las columnas inicio_s y fin_s quedan vacías deliberadamente: no son marcas verificadas. No se presupone que el montaje de 110.11 s incluya la canción completa.

Decisiones editoriales pendientes de cotejo con la voz:
- L05: la captura dice 不死鳥 (fénix), mientras que JOYSOUND registra 不死蝶 (mariposa inmortal). La traducción conserva provisionalmente la lectura de la captura.
- L27: se transcribe la captura tal como aparece, sin completar la partícula が.
- L32: se conservan las palabras entre paréntesis; determinar si son voz secundaria, variante o parte cantada en PSP.

## Extracción de audio efectivamente realizada
Se reabrió MOV00_ES.pmf (SHA-256 e79f03347860ff2ac5049bcfc1be9b9e6dfe6f9435a8fde565ef76a4b981d82c). 886 PES privados, concatenación de payloads tras cabecera privada de 4 B. 1.785.248 B, 2374 bloques de 752 B, cada uno con cabecera 0fd0285c00000000 y payload ATRAC3plus de 744 B. SHA-256 flujo 9875764a09e960e0d86bfeb7bda8b3a05b12505c023545009729de29add8355a; SHA-256 payload 8f2889b176cf56d35dc4fe62b200b7ab486eba23192366ff77b7ab0e5ba9817e. Se encapsuló en WAV extensible y FFmpeg decodificó sin errores a PCM estéreo 44100 Hz, duración 110.248345 s. Primer PTS audio 85069, video 90000 (90 kHz), adelanto audio 54.789 ms. Para referencia privada se recortaron 2416 muestras al inicio y se remultiplexó video sin recodificar con AAC; ffprobe verifica inicio cero de ambas pistas, duración 110.110 s y 3300 fotogramas. La versión MP4 no es el PMF de distribución, ni conserva la codificación ATRAC original; el PMF aprobado sigue intacto.

Código extraer_audio_mov00.py reproduce el procedimiento; la copia Git no se ejecutó por separado. No se publica audio o video del juego en GitHub. Archivos privados: MOV00_referencia_sincronizacion.mp4, SHA-256 002f554b2d307bf475016ed37102413cf9c4bfe5fde5bd32f050eb81a1b4cc0f; MOV00_Rosa_pecadora_JP_ES.tsv, 34 líneas de letra, copia local entregada.

## Estado
Letra aportada: traducida editorialmente (34/34 líneas de las capturas). Se buscaron referencias con sincronización pero no se recuperó una pista temporal utilizable. No hay herramienta disponible de alineación vocal japonesa ni escucha verificable en este entorno. No se asignan tiempos estimados como si fueran sincronizados; queda pendiente identificar qué versos contiene el montaje PSP y sus intervalos reales, exportar SRT, ejecutar subtitular_mov00.py con el SRT verificado, comprobar capacidad por AU/GOP, validar audio y advertencia intactos, y probar la película completa en PPSSPP. No se modificó MOV00.PMF en esta tanda. Su estado sigue siendo parcial, no acumulativo.
