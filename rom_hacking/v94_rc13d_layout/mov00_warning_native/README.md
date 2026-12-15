# MOV00.PMF — advertencia inicial localizada y candidata visual ES

Fecha 2026-12-14. Fuente: ISO originales aportadas. Estado: **CANDIDATA_VISUAL_VIDEO; no integrada**.

Se localizaron y extrajeron ambos /PSP_GAME/USRDIR/MOV00.PMF directamente del ISO9660:
- JP offset 375390208, 15771648 bytes, SHA-256 e0abe4bb6f8070268dd89eed2a86d2efd171f751db60e936b9731e6a93183752.
- US offset 217907200, 15800320 bytes, SHA-256 b78f0aecdae5486b8798c39a4820528660944edd3931a8e83d4474514f276191.
- Fotogramas decodificados FFmpeg 480×272. Muestras 0–5.9s, 10 fps; ambas advertencias están incrustadas en el vídeo, antes de la siguiente escena. No es TXP ni capa de texto del motor. La versión US mantiene el fondo, con diferencias de sincronización al fundir y un texto adaptado.

JP: テレビの前の者達へ / ゲームをする時は 部屋を明るくして / オレ様より テレビから離れて / プレイするのだ！ では、いくぞ！
US: To my loyal peons! / Keep your distance from the screen / and make sure to keep a light on! / Well, get to work!
ES candidata (decisión editorial: español latinoamericano; pantalla en vez de televisor, según soporte PSP, y preservación de la comparación arrogante del original JP):
A los que están ante la pantalla
Jueguen con la habitación iluminada
y más lejos de la pantalla que yo.
¡Y ahora, a jugar!

Método nativo: fotogramas de 2s JP y US; extracción de máscaras de glifos ingleses por color y recortes; reconstrucción convencional de A, J, Y, j y punto, espejo de d/p para b/q, tildes y ¡. Composición con contorno y sombra ajustados al modelo US. Fondo recuperado combinando ambas versiones y restauración local por interpolación Telea (OpenCV; sin IA generativa). En 11143 píxeles de máscara coincidente no hay fondo limpio verificable; restauración aproximada. 26190 píxeles finales distintos al fotograma JP, incluida tipografía. No se afirma preservación exacta del fondo bajo el texto. El vídeo de prueba aplica delta al flujo original con factor de fundido medido, 174 fotogramas a 30000/1001, deja intactos los últimos 7 fotogramas antes de codificar. La recompresión MP4 puede modificar otros píxeles.

Entregas locales (no se publica arte comercial ni vídeo en GitHub):
- MOV00_advertencia_ES_previa.png, 150295 B, SHA-256 975b7a733cd065f8155ebd2d752c29b41c4146a932ae184cede0a08b41c35246.
- MOV00_advertencia_ES_previa.mp4, 145491 B, SHA-256 97ef661aa71bf58c2bffd2267c5613b82d70469658f30e682e7213a2e6a10c10. Sin audio, solo 5.8s, NO PMF válido ni parche.
- preview.py reconstruye el método local, sin publicar fotogramas originales ni editados; la versión del script publicada no se ejecutó por separado, dependencias/FFmpeg pueden variar hashes.

Se arrancó ISO JP original en PPSSPP 1.20.4 con Xvfb y SDL_AUDIODRIVER=dummy tras cambiar .env de una copia extraída de AppImage. Se observó memoria y NIPPON ICHI SOFTWARE PRESENTS, no llegó a la advertencia durante la prueba. El hallazgo se verificó por decodificación directa del PMF, no por reproducción en emulador. Pendiente: aprobación visual, restauración más fiel si aparece fuente limpia, reconstrucción PSMF con video/audio y temporización compatible, preservar resto de película y audio, presupuesto binario, integración acumulativa y validación PPSSPP.
