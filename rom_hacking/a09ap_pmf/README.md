# A09AP — auditoría y restauración de los nueve PSMF
Base acumulativa: A09AO. ISO fuente: ULJS00183 japonesa original, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.

La reparación A08Z de MOV00 reponía PES de vídeo en sus sectores originales, con relleno H.264, y conservaba audio, SCR y temporización. A09J volvió a redistribuir los PES al reintegrar logotipos. Auditoría de A09AO: los 9 PMF tienen cambios estructurales, 233 GOP y 7365 sectores con cambios en distribución de paquetes; no faltan fotogramas al decodificar externamente. Es un riesgo de compatibilidad con la reproducción PSP, no demostración de que todos los vídeos se cortasen en Android.

A09AP restaura la geometría de paquetes nativa de los nueve archivos, sin revertir las imágenes/subtítulos traducidos. 7648 sectores de audio, cabeceras PSMF, SCR, tamaños de archivo y directorio ISO intactos. Verificación independiente: 28482 fotogramas y todas las marcas temporales de presentación decodificadas iguales a la fuente japonesa (MOV01 y MOV06 conservan sendas irregularidades preexistentes en la lectura FFmpeg). En ciertos grupos, los puntos de anclaje PTS se reasignan a la AU real alineada sin modificar la línea temporal. 225/233 GOP reparados conservan las imágenes decodificadas idénticas a A09AO; 8 se recodifican por presupuesto nativo (442 fotogramas incluidos en esos grupos, PSNR mínimo 41.869 dB). No se reconstruye audio ni dibujo. El resto de la ISO coincide byte por byte con A09AO. Los 18 DLC A09AN no tienen PMF en sus directorios NIS; se conservan sin modificación.

## Reproducción
Scripts para ejecutar sobre copias locales autorizadas, no contienen recursos del juego:
- colocar JP.iso y A09AO.iso en el directorio de trabajo padre y el parche A09AO bajo out/;
- disponer de los módulos previamente documentados de A09AN/A09AK (build_a09an.py, build_a09ak.py, audit_charhelp.py) en ese directorio padre; prior/ contiene las utilidades de A08Z.
- audit_probe.py, structure.py: extraer y auditar los PMF fuente y A09AO.
- repair_all.py: reconstrucción de nueve PMF, con dynamic_fit.py.
- verify_all.py: compara el total de fotogramas y la línea temporal completa.
- fix_timeline.py: alinea los inicios de AU en los cuatro archivos donde la primera reconstrucción produjo desviaciones en la lectura FFmpeg. Repetir verify_all.py. No se admite ninguna divergencia nueva al construir.
- build_a09ap.py: produce la ISO acumulativa y xdelta VCDIFF; verifica la reconstrucción completa desde JP comparándola contra la ISO esperada.
- A09AP_QA.json: hashes y comprobaciones finales. El parche se entrega aparte, no se publican ISO, vídeo, audio ni DLC en el repositorio.

Parche experimental: pendiente de confirmar reproducción completa de todas las rutas originales en PPSSPP Android/PSP.
