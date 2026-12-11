# Requisito de integridad y audio — 2026-12-11

Por instrucción expresa del usuario, las pruebas de aceptación deben ejecutarse con la ISO completa, todos sus recursos y audio habilitado. No se admite silenciar BGM, voces, gritos ni efectos, rellenar archivos ausentes, sustituir recursos por datos vacíos o eludir verificaciones de integridad. El audio debe comprobarse mediante reproducción o captura efectiva; un backend dummy no acredita funcionamiento sonoro. Conservar vídeos, imágenes, avances históricos y compatibilidad con los 18 DLC. Comprobar instalación base y variante con DLC.

La prueba diagnóstica previa P06/P07 con archivos de sonido incompletos y audio deshabilitado no cuenta como aprobación. No demuestra regresión de P07 ni certifica arranque. El bloqueo es la ausencia de 116798137 bytes de los archivos de sonido en la copia de trabajo. Recuperar ISO japonesa original de 854360064 bytes con SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55 antes de repetir prueba dinámica. No se modifica el instalador ni se publica una ISO incompleta.

Estado: QA integral y audio pendientes; runtime_certified=false; release_allowed=false.
