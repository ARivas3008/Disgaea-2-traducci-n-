# Sesión 03 — Visualización nativa de diálogos (ULJS00183 1.02)
## Alcance
PPSSPP 1.20.4. Pruebas controladas del motor en la ISO original y arranque de una ISO diagnóstica independiente. No se recuperó el acumulado RC02. No se modifica main ni el maestro V90-P09.
## Fuente y renderizador
Se extrajo START original y se verificaron sus tres miembros FontB contra tools/font/v91_p02/font_recipe.json. Los 42 glifos históricos se reconstruyeron con hashes exactos; 90 alias ASCII y 28 códigos privados adicionales (118 en total). Faltan alias para backslash, ^, acento grave, | y ~; no se certifica cobertura visual completa. Se encontraron en RAM fontB.fnt 0963B240, fontB.ftd 09640D00 y FontB0001.txp 09666BD0, coincidencia byte a byte con originales. Se instalaron tablas, textura y hook RC03 temporal; se restauraron después del ensayo aislado.
## QA-009 — Duplicación por almacenamiento de fila
- Prueba: primera frase aprobada del evento 101, “—Oye, ¿de verdad vas a hacerlo?”, 30 caracteres, 60 bytes F0, avance previsto 230 px.
- Observado: la primera fila muestra el texto y la segunda repite “lo?”. Causa probable: las filas comparten una estructura con paso de 56 bytes; el renderizador recorre hasta cero. La escritura sobrepasa el límite de una fila aunque quepa visualmente.
- Corrección provisional: restricciones simultáneas de ancho y bytes codificados. Usar 56 bytes de ranura como hipótesis conservadora, máximo 27 códigos dobles (54 bytes más terminador); no es solución definitiva. La primera frase se dibujó íntegra en dos filas, sin la duplicación observada. El ancho candidato 272 no se certifica globalmente.
- QA-010: en la inyección sobre una escena originalmente de una sola línea se dibujan dos filas, no se demuestra la tercera. Las frases 2 y 3 solo se observaron parcialmente en esas capturas; la página adicional de la tercera se inyectó manualmente, no mediante avance de control nativo. El retrato de Adell es de la escena de prueba, no el hablante editorial de la tercera frase. Nombres japoneses sin modificar.
- Primera serie de capturas desplazada un caso por latencia de imagen; se repitió con espera y se conservaron las capturas estables verificadas.
## QA estática
Nuevo módulo [layout_bounded.py](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/v94-rc03-native-recovery/rom_hacking/v94_rc03/layout_bounded.py): 8 casos positivos (4 textos por 2 y 3 filas), conservación exacta de texto y límite de bytes/píxeles; 4 entradas inválidas rechazadas. Adaptación de la lógica voraz P04, no integrada aún en compilador acumulado.
## ISO diagnóstica
Se reconstruyó desde el original una ISO local independiente con 42 glifos V91, alias RC03 y 3 grupos de evento 101. SCRIPTPACK preserva tamaño y posición original; 372 bytes de espacio restante en TALK después de alias; START recomprimido con compresor nativo (recompresión original exacta) y reubicado alineado. SHA256 ISO b21fd25d30102958c4d8d385bbf7580727f19032d7e77a0cc083b93a51b08e8a. Arranque y prólogo JP observados, no certificada todavía en ritual. No se distribuye ISO ni se genera EXE.
## Evidencia
ZIP local entregado en chat: Disgaea2_QA_V94_sesion03_dialogos.zip, SHA256 3b977674518e906e270a79c7a7fd812f8c6c968b9e03edf428f49dee36072afd, CRC verificado. Contiene 25 entradas: capturas reales, arneses, código de reconstrucción, logs y manifiesto. No incluye ISO ni respaldos RAM. Imágenes no publicadas como binarios en GitHub; hashes de referencia:
- Original: 01_actual.png 6a0710c138abfcab872b0c34410c399b70f100b33e9f5c949261898b01510290
- Fallo duplicación: 02_frase_es.png 9367cb86ee1bc8d3c127a1c2067cdfeb9fbc790838ef570167463e01f53ce95a
- Frase corregida: validada_frase_1_p1.png 7d57ac5976ab6959927f7e83b29c55922482a16dbf9c27bcd582635da125aa14
- Glifos áéíóú ÁÉÍÓÚ ñÑ üÜ ¡¿? —: validada_glifos_p1.png 6efc44144ebe213a60a33f47d168247c6839ce3f18446e5122c7fc1aeab13842
## Próximo criterio de cierre
Identificar referencias de almacenamiento, carga, dibujo y revelado progresivo de filas. Ampliar o redirigir búfer de manera segura; demostrar tres filas, ausencia de duplicación y uso del ancho real con texto español desde SCRIPTPACK; validar avance nativo, retrato y nombre. Mantener restaurabilidad. No certificar toda la fuente, ritual ni juego hasta completar pruebas.

## Actualización: reconstrucción limitada
Segunda ISO diagnóstica, no ejecutada aún, con tope de 27 caracteres F0: 3 grupos / 4 páginas, SCRIPTPACK 3.362.798 bytes, SHA256 `f3a183919c9415798ce8807c1e8448481321f6dc5ddc34f437400c46a1d880c3` (idéntico a RC03 histórico), crecimiento 221 bytes y 371 libres en TALK. START SHA256 `2bb4fd9cbc04938a964eeae0ff330ba87e5541f69381b9c9665468c789ec76e1`; ISO SHA256 `f7af7ff0d72e09d7fe0d87792b1bb3d9b0262cf89e018dba99a4a337d626fcdf`. Auditoría actualizada en commit `83e43c1e19ebfd9e08c27a577f831b33147b2a4e` con límite doble; no ejecutada con RC02. Ensayo adicional de dos filas bloqueado por conexión al depurador, no se cuenta. Pendiente tercera fila y avance nativo.
