# Regresión visual: carteles de localidades (A09G)

Reporte 19/12/2026: «Los carteles de localidades se ven pequeños», captura de Aldea de Holt. Medición aproximada en el área de juego del PSP (480×272): marco centrado ~112×29 px; texto visible ~60×12 px. La captura puede incluir filtros de PPSSPP.

Verificación estática en A09G efectivamente entregada (SHA de ISO d0346e8083fb17c52ef7369f9db8738d12ed41f1b10593cf4c583b70cbc0125c): el nombre de Aldea de Holt está en DUNGEON.DAT y START_JP.LZS/dungeon.dat, primer campo (80 bytes por registro, campo de nombre de 21 bytes). La ISO JP original contiene el nombre japonés en ambas ubicaciones. No es una imagen del texto. 165 nombres externos y 218 internos; avance máximo con resolución de marcadores 282 px, Holt 79 px a escala 1 según métrica de fuente. Se pudo iniciar A09G en PPSSPP 1.20.4 y cargar una partida suministrada (base del último capítulo), pero no se reprodujo todavía el cartel de transición.

Propuesta: localizar exclusivamente el render de cartel de localidad, conservar fuente e imagen de marco nativas, aumentar tamaño base del marco y del texto, centrar según métricas, ajustar ancho dinámicamente (mínimo de referencia 150 px, margen suficiente; textos largos hasta 282 px a escala 1), conservar límites de pantalla y animación. No cambiar las rutinas globales de fuente ni acortar nombres por defecto. Contrastar captura JP/USA y caso original, probar nombres cortos y largos. Los números propuestos son objetivos de diseño, no dimensiones verificadas del futuro parche.

Estado: pendiente de localización y validación de la rutina exacta; sin modificaciones de ISO en este reporte. No se afirma corrección aplicada.
