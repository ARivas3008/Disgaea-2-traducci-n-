# Prueba diferencial: tercera etapa y vuelta al título (20/12/2026)

PPSSPP 1.20.4 Linux, OpenGL, escala interna 1× (480×272), dos perfiles separados. Misma partida normal japonesa del capítulo 2, nivel 385, 2 vueltas, procedente del ZIP de guardado aportado por el usuario. No se guarda ni publica la partida. La etapa estaba superada una vez. La partida instantánea aportada es de otro formato/versión de PPSSPP y no se ha podido reproducir en 1.20.4; esta prueba no equivale al caso exacto con diálogo de primera visita.

Ruta: Continuar → cargar → aldea → guía dimensional → Llanura de las afueras → El refugio del huraño (tercera etapa) → Inicio de fase → menú de batalla → Salir → Sí → título. Por transición, 180 swaps consecutivos por ISO (720 capturas de pantalla total); captura adicional del FBO de color cuando está disponible.

## Entrada a etapa

| Evidencia | A09H | JP original |
|---|---|---|
| Negro absoluto RGB 0, 130560 píxeles | 4998–5002 | 5056–5060 |
| FBO RGB 0 en swaps negros capturados | 4998–5001 | 5056–5059 |
| FBO sin muestra en quinto swap negro | 5002 | 5060 |
| Lecturas de ISO | 21 | 21 |
| Lecturas idénticas (offset, tamaño, orden, contenido) | 21/21 | 21/21 |

Se cargan rangos de ANMPACK.DAT, MAPPACK.DAT, SOUND_01_JP.DAT y TXPPACK.DAT. Los rangos leídos en esta transición coinciden byte por byte, no se afirma que coincidan los archivos completos. Ambas llegan al mapa e inicio de fase. Ausencia de sprite aislado/blancos en los 5 swaps de negro absoluto. El fade tiene la misma secuencia de intensidades máximas (33→15→1→0→19→49→75→101), con diferencias de texto e imagen permitidas. Se observaron diferencias en la imagen del mapa después del negro; no se han asignado individualmente.

## Salida de batalla a título

| Evidencia | A09H | JP original |
|---|---|---|
| Swap negro absoluto | 6046 | 6136 |
| FBO correspondiente negro absoluto | sí | sí |
| Lecturas ISO | 15 | 15 |
| Lecturas con bytes iguales | 13 | 13 |

Mismo orden y tamaños de lectura. Las dos lecturas no idénticas corresponden a TXPPACK.DAT, offsets ISO 521476096 (131072 bytes) y 521607168 (2048 bytes), durante retorno al título, donde el contenido visual fue localizado. No se observa sprite aislado en la transición capturada.

## Interpretación

Se verificó la limpieza real de pantalla en dos transiciones adicionales y no se encontró divergencia de acceso al recurso de la tercera etapa. Esto descarta una falla **constante** de limpieza de esos caminos. No descarta un defecto intermitente, una transición de guion distinta, un problema de caché de texturas o una orden de sprite residual en otro estado de ejecución. No debe alterarse indiscriminadamente VRAM ni las rutinas comunes sin reproducir el fallo. Siguiente paso: con save state compatible, capturar la lista GE exacta del fotograma anómalo y rastrear si el sprite se emite después del clear (PRIM, VADDR, textura y origen de orden), o queda en presentación por un desajuste FBO/pantalla. Comparar con el mismo estado de progreso en original.

Reproducción del análisis: hook_fbo.c, launch_fbo.sh, verify_transition.py y STAGE_RESET_VERIFICATION.json en esta carpeta. El launcher documentado anteriormente se adaptó para dos perfiles con el mismo guardado privado y rutas ISO locales. Sin cambios a la ROM ni a texturas manuales. Sin publicación de binarios o datos de partida.
