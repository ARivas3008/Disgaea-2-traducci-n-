# A09H — diagnóstico del framebuffer, VRAM y sprite de transición (19/12/2026)

## Estado
Diagnóstico de solo lectura. No se modificó la ISO A09H, ninguna textura aprobada ni el ejecutable. El defecto concreto del mapa **El refugio del huraño** permanece pendiente de reproducción. La foto del usuario muestra parte del sprite de Adell en la parte superior de una pantalla negra. Es distinto de los puntos blancos intermitentes reportados al omitir el primer PMF.

## Comparación dinámica
- ISO original ULJS00183: SHA-256 `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`.
- A09H: SHA-256 `3dce3b5841fdcdd56db9d39ac90378cbb615bbfe232b650e4a28fcb2489bc0c6`.
- PPSSPP SDL 1.20.4 Linux + OpenGL/EGL offscreen, resolución 480×272, perfiles independientes. Se localiza MOV00.PMF por lectura ISO (offset 375390208); START se inyecta cerca del swap 490. No se cargó el PPST del usuario, de versión incompatible.
- Instrumentación host: interponer `glClear`, `glDrawArrays`, `glDrawElements` y `SDL_GL_SwapWindow` (hook C). Registrar máscaras, FBO vinculado y swaps; leer el color del FBO de renderizado y del framebuffer de salida mediante `glReadPixels`. La lectura del FBO es de la región visible 480×272, no del padding. Se restaura el FBO de lectura y alineación de empaquetado. La orientación vertical del FBO se normaliza en el análisis.
- Instrumentación PSP: leer exactamente 2 097 152 bytes de VRAM emulada en 0x04000000 mediante WebSocket de PPSSPP, en seis pausas por ISO. La llamada `gpu.buffer.renderColor` devolvió "Could not download output" en estas 12 pausas; por eso la comparación gráfica intermedia se hizo en los FBO reales de OpenGL, no se atribuyó a esa API ninguna captura inexistente.

| Prueba | A09H | Japón original |
|---|---:|---:|
| Swaps con FBO emparejado y siguiente presentación disponible | 162 | 161 |
| Coincidencia RGB exacta con presentación siguiente | 160 | 159 |
| Coincidencia RGB exacta con presentación actual o siguiente | 162 | 161 |
| Swap con cero RGB en ambos (buffer de render y de salida) | 512 | 512 |
| Swaps sin limpieza de color en ventana -4/+100 | 0 | 0 |
| Lecturas completas de VRAM de 2 MiB | 6 | 6 |

Ambas versiones limpiaron color, profundidad y esténcil (máscara GL 0x4500). Los dos pares por ISO que no coincidieron con la presentación siguiente sí coincidieron con la actual (swaps 511/512, mismos en ambas versiones). El desfase de hasta un swap es un comportamiento observado en ambas, no evidencia de corrupción. En swap 508 se dibujó el texto de carga correcto en FBO (Cargando... / Now Loading); en swap 512 ambos buffers estaban totalmente negros; luego entró el título. No hay puntos o sprite de personaje residuales visibles en esta transición capturada.

Los primeros 512 KiB de la VRAM leída son cero en las doce muestras, pero otras regiones mantienen datos y cambian durante la salida del vídeo. Esto es normal en memoria gráfica y **no demuestra** una fuga del framebuffer; no es válido tratar toda la VRAM como una imagen ni exigir que todas sus regiones se borren. El emulador puede mantener recursos y superficies fuera de la VRAM sincronizada. Comparación de FBO y salida es evidencia directa de la imagen visible.

## Revisión de recursos de animación (complementaria)
- 240 entradas TXP, 569 ANM (1761 bloques, 3929 planos, 5137 descriptores de paleta) en la comparación original/A09H.
- 34 TXP cambiados; 12 entradas de canal alfa cambiaron, ninguna de alfa cero a visible; 2 CommonColor sin cambios no se clasificaron por formato particular.
- 38 ANM cambiados, ninguna paleta ANM cambió. Se detectó un cambio de estructura en START_JP.LZS/anm0000.dat bloque 68 (35328→41296 bytes, 18→19 rectángulos; mismo plano de glifos 256×96). No se demostró relación con el sprite de Adell.
- No se alteraron paletas, gráficos ni buffers a raíz de una hipótesis.

## Próxima comprobación específica
Obtener un guardado normal de memoria PSP (carpeta ULJS00183... de PSP/SAVEDATA, no un PPST) inmediatamente antes de entrar a El refugio del huraño, o un PPST compatible con PPSSPP 1.20.4. Repetir transición exacta en original y A09H y registrar FBO/VRAM + dump GE del fotograma problemático; el dump permite distinguir si se vuelve a dibujar el sprite por una lista de comandos GE o si queda realmente en el framebuffer de una escena previa. Repetir en Android/renderer del usuario si el fenómeno no se reproduce en Linux. No imponer una limpieza global de VRAM, que destruiría recursos válidos y podría causar fallos nuevos.

## Reproducción
Los scripts esperan perfiles separados en las carpetas de prueba. `hook.c` es el registro básico; `hook_fbo.c` agrega lectura del FBO. Compilar ambos con `gcc -shared -fPIC -O2 -o hook.so hook.c -ldl` (análogamente hook_fbo). Los lanzadores reproducen la estructura de rutas del entorno de QA, no contienen ISO ni activos. Ajustar ROOT y las rutas a PPSSPP/ISOs autorizadas según el entorno. Ejecutar launcher y controlador Python en el mismo entorno de procesos/red; habilitar depurador remoto únicamente en red local de pruebas. `analyze.py DIRS -o report.json` analiza los resultados; `audit_sprites.py inventory.json original.iso patched.iso report.json` ejecuta el análisis estático con el inventario de transition_qa. Requiere numpy, Pillow y websockets para las pruebas respectivas. Los JSON contienen métricas, no bytes de juego o capturas de gráficos.

Fuente de referencia de depurador: https://github.com/hrydgard/ppsspp/wiki/How-to-create-a-frame-dump
