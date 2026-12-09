# RC12F — prueba visual real del prólogo aprobado

Fecha: 2026-12-09.

## Reproducción
- Se recuperó de Library la copia de texto Disgaea2_RC12F_approved_prologue_manifest.txt (56464 bytes). SHA-256 medido: 5840a3beccc25b54fad56654e9392089eba817bc5d48c23afc7aecf8dad8b3a8, igual al fijado en chapter_overlay.go. No se usó RC12E.
- ISO original JP: 854360064 bytes; SHA-256 medido afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.
- XOR zlib aplicado solamente a anm7101.dat/block1/plane0, offset 610682240, tamaño 131072 bytes; 44250 bytes modificados. SHA-256 original 4d5f2a5d10fd12b0421be45dafd790498882f602e008f06df3eb00d016c26dad. SHA-256 destino medido b42fcd5829a0f24c9e4143a22cf490d41a1ad746fd3b7cf73eeeff128d086d36, idéntico al manifiesto aprobado.
- ISO diagnóstica prologue_only.iso: SHA-256 e567481abeca5420bd4105c60f8196de1103a661bc0aa27647caf01cf86be801. No se modificó original ni se distribuye ISO.
- PPSSPP 1.20.4 Linux, Xvfb 960×544, OpenGL software, SDL dummy audio. Sin modificar ELF ni omitir inicialización de sonido en código de juego. Arranque, menú y nueva partida observados. Se cerraron procesos de prueba al finalizar.

## Evidencia visual real
- PASS: aparece «El mundo demoníaco...» sobre el escenario original, centrado, sin recorte visible. Captura qa_rc12f_prologue_scene_3.png, SHA-256 7b0e65b1594f1df1bc4e0851e46591fbf655b90352dc14e112f6a5629146d1fc.
- PASS: transición a «Un mundo maligno que se extiende por el universo. / Una tierra donde seres siniestros viven / a merced de sus instintos, sin orden ni ley...» sin desbordamiento visible. Captura qa_rc12f_prologue_scene_5.png, SHA-256 f1bed7b0358f931da9635464f5769c245a42b97652aa5098aae31fc4a347fede.
- INCONCLUSO: el segundo bloque permaneció idéntico en capturas posteriores a pesar de intentos de avance (Circle, Cross y Tab). Proceso activo. No se determina si es espera, temporización o bloqueo; falta control equivalente en ese punto y captura de las frases restantes, incluida «vez». La z aprobada está incluida en el recurso exacto por hash, no se afirma que haya sido observada en pantalla durante esta sesión.
- Las capturas PNG se entregan en la conversación; no forman parte de este commit.
- La prueba es exclusivamente del prólogo gráfico; no se probó aún el acumulativo narrativo/tipográfico/DLC. Se conserva aprobación histórica del recurso sin declarar nuevos cambios aprobados. release_allowed=false.
