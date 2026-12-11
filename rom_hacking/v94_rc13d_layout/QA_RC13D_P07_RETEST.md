# RC13D-P07 — Reprueba del 11-12-2026

Se reejecutó TestCompact21 con los recursos privados exactos: PASS (2,70 s), cuatro cambios de 1105 registros, restantes miembros START intactos, cinco variantes DLC verificadas por hash y rechazo de START corrupto. TestDiagnosticGraphics21 PASS; TestDiagnosticResources21 PASS. START P07 aa040f1003d89ee29670e6f21f3d8f27b292205960d96f13f9083018cf6b966d; VM P06 73d713c990a5f57ce60e0800d457f0e4ec54460dc91e3e2b0a5b4bd677835892; EBOOT P06 339c6f99f38c5d66c0b33b67f2645e530add594f2b6e7889aab064e63fcc17f1.

## Límite del archivo original
ZIP de origen: tamaño informado por servicio 404886690 bytes; copia montada 270172160 bytes. La recuperación anterior conservó 737561927 bytes descomprimidos de los 854360064 requeridos. El delta base D2DP1 tiene 436 operaciones, con una región de copia no disponible de 116798137 bytes, íntegramente en SOUND_01_JP.DAT (parcial) y SOUND_02_JP.DAT. La petición de transferencia de bytes originales se rechazó por superar 104857600 bytes.

## Prueba dinámica limitada
Se construyó únicamente una copia privada diagnóstica con hueco de audio leído como ceros, sin modificar el instalador ni eliminar sus controles de hash. Se reconstruyeron los recursos de texto, VM, nombres, CHAR, DUNGEON y gráficos, con las preimágenes y salidas individuales verificadas. Control P06: mismos recursos y hueco, START P06 exacto. PPSSPP 1.20.4, OpenGL software, audio desactivado. Ambos logs registran Booted pero ambos permanecieron en pantalla oscura; ninguno llegó a título ni combate. No se puede atribuir el resultado a P07 ni afirmar que se haya resuelto ninguna superposición. Los ocho marcadores de memoria/ejecución buscados no aparecieron en esos tramos; esto no certifica ejecución satisfactoria.

El instalador acumulativo sigue en P06. No se publica ISO diagnóstica ni se generan parches que eludan la validación. Se necesita recuperar el original completo, idealmente en volúmenes menores de 100 MB, y verificar SHA256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. 
Evidencia local RC13D_P07_Prueba_Diagnostica.zip SHA256 c58d3e46075507a23b859853e500ca74130e06fe4420fad46da05d7c98d98769: logs, dos capturas reales de pantalla oscura e informe JSON.
runtime_certified=false; release_allowed=false.
