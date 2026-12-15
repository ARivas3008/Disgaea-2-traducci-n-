# MOV00.PMF — fuentes de la canción y prueba de subtitulado (2026-12-14)

## Referencias verificadas
- Nippon Ichi Software: https://nippon1.jp/fun/interview/int_dis2p.html — entrevista oficial a Tenpei Sato; identifica 罪な薔薇 como tema de apertura de Disgaea 2 Portable.
- https://www.youtube.com/watch?v=_uP59FDPZng — resultado indexado: canción completa con subtítulos inglés/español; no se pudo acceder a su pista de subtítulos con la herramienta web.
- https://www.youtube.com/watch?v=qMOgE7jJNcc — referencia visual de la apertura PSP (resultado indexado).
- https://iwakuraproductions.wordpress.com/2017/02/ — traducción inglesa de aficionados, febrero de 2017.
- https://iwakuraproductions.wordpress.com/page/5/ — publicación de 16 de febrero de 2017 que documenta la sustitución de mov00.ogm en Steam con subtítulos. No equivale a un PMF válido de PSP.

El script del usuario se revisó buscando el título de la canción: solo se encontraron acotaciones de créditos con "A Sinful Rose's Fragrance" en las líneas 9847 y 9890, no una transcripción sincronizada de la letra de la apertura. No se copió ni tradujo íntegramente la letra externa; no se descargó el OGM. Las fuentes no acreditan permiso de redistribución de subtítulos. Pendiente obtener texto aportado por el usuario o autorizado y cotejarlo con la pista japonesa PSP.

## Prueba real de ingeniería
Se conserva MOV00_ES.pmf aprobado (SHA-256 e79f03347860ff2ac5049bcfc1be9b9e6dfe6f9435a8fde565ef76a4b981d82c). subtitular_mov00.py admite SRT UTF-8, una o dos líneas, tiempos relativos al primer fotograma, sin solapamientos y nunca antes del fotograma 177. Incrusta texto con Pillow/NumPy en YUV420p, DejaVu Sans 18 px, blanco y borde negro. Recompone únicamente los GOP afectados en H.264 y rellena las AU con NAL de relleno, manteniendo tamaño de cada AU original. Si algún GOP excede el presupuesto de bytes, aborta sin publicar salida. Verifica decodificación completa y hashes de fotogramas fuera de los GOP afectados, PES no vídeo y cabeceras de vídeo.

Prueba ejecutada: python subtitular_mov00.py MOV00_ES.pmf prueba_tecnica.srt MOV00_test_sub.pmf
- La muestra contiene solo el título Rosa pecadora en un intervalo arbitrario 41.250–43.100 s. No es una letra ni una sincronización musical.
- GOP [1236,1293), QP30; 55 fotogramas con subtítulo, 57 recodificados.
- 3300 fotogramas decodificados sin errores; 3243 idénticos a la base aprobada, incluidos los primeros 177.
- Tamaño 15771648 bytes; PES no vídeo, incluido audio original, idénticos.
- SHA-256 candidato de prueba: 300e69b8878965afff3c6ca2a49b4488db28581bb6e3811f3c3e0521f705b0ab.
- Captura local MOV00_prueba_subtitulos.png SHA-256 e44cdea924e5d7d5303b03e189229e239e1bda8f4110074ca61fe45b7dc13bdb. Revisada visualmente, texto legible.
- SHA-256 script local: c9985cf8fb4d51d5f2d7d7845c2398b1c7812c46e1b0aa1d22c12529371a1244; blob Git local: 33c81ed31c0596d688bb560617d68f06490c38d5.
- No se ha ejecutado esta nueva prueba en PPSSPP ni aplicado al acumulativo. No se publica PMF o capturas propietarias en GitHub. La prueba no sustituye el PMF aprobado; el estado de MOV00 sigue siendo parcial. El presupuesto de todos los GOP aún no se certifica para la letra completa.

## Fuente editorial seleccionada

Por delegación del usuario, se selecciona como referencia primaria de la letra japonesa de 罪な薔薇 la ficha de JOYSOUND, https://www.joysound.com/web/search/song/114080 (intérprete YOKO; composición Tenpei Sato). La entrevista oficial https://nippon1.jp/fun/interview/int_dis2p.html confirma su condición de tema de apertura de PSP. La traducción de Iwakura se conserva solo como contraste interpretativo secundario. No se adopta una traducción inglesa como texto maestro. El título del proyecto sigue siendo Rosa pecadora. Prioridad: letra japonesa, sentido y tono gótico, segmentación por frase cantada y sincronización con el audio de MOV00, no con la canción completa de álbum. No se reproduce la letra externa en este registro ni se declara integrado el subtitulado musical. Se mantiene el PMF con la advertencia V2 aprobada.
