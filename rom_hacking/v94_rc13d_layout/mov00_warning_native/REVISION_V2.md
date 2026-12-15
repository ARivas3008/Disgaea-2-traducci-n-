# MOV00 — segunda pasada de pulido nativo

Fecha: 2026-12-14. Estado: CANDIDATA_VISUAL_VIDEO_V2; no integrada.

Se reextrajeron los dos PMF originales desde las ISO aportadas, con hashes idénticos a los de README.md. Se reabrió la previa V1 y se examinó a 2×; los defectos principales eran halos gruesos, glifos recortados y residuos de letras contiguas. Se decodificaron 60 muestras por edición (10 fps) y se calcularon medianas de los fotogramas 12–44 para reducir artefactos temporales. Se ampliaron los márgenes de recorte, se aislaron componentes conectados y sus bordes suaves; se seleccionaron recortes alternativos de c, h, t, n y a. Se ajustó el espaciado, la línea base, la sombra y el contorno. Las letras ausentes y signos se reconstruyeron por trazos convencionales. La traducción V1 no cambia.

Fondo: se recuperaron píxeles disponibles de ambas versiones con transición suave; en las máscaras coincidentes (11788 píxeles) se aplicó interpolación local Telea, no IA generativa. Sigue siendo una aproximación; no existe prueba de que corresponda al fondo limpio original. La imagen final difiere en 29378 píxeles de la mediana JP. Los márgenes negros y las áreas no afectadas se mantienen.

Entregables locales:
- MOV00_advertencia_ES_pulida_v2.png, 480×272, 157654 B, SHA-256 3e843042e3ea5cb8710499a0c607997fc917a9e67c54e3a85ceef6260bed8da3.
- MOV00_advertencia_ES_pulida_v2.mp4, 167580 B, SHA-256 0880874b6458c81791ec1bd2cf65bd035b2f83f4768b0f489f0909580f8a3c19; 174 fotogramas, 30000/1001 fps, 5.8 s, sin audio. Delta escalado por intensidad del fundido de cada fotograma; los últimos siete fotogramas quedan intactos antes de codificar. La codificación MP4 no conserva los píxeles byte a byte. No es PMF.
- preview_v2.py reconstruye el procedimiento usado en las celdas de trabajo; la copia publicada no se ha ejecutado de forma independiente. Se conservan README y preview.py de V1.

Pendientes: aprobación de V2, restauración del fondo si aparece una fuente limpia, reconstrucción PMF con audio original, presupuesto de bytes, reinserción acumulativa y pruebas en PPSSPP. No se modificó la ISO ni se publica arte propietario completo.
