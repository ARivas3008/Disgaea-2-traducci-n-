# Atlas 22 — edición nativa del mensaje de espera

**Estado: candidato binario probado en ISO JP original. No integrado todavía en la instalación acumulativa P14.**

- Fuente editorial: p022_Atlas_22 (JP/EN), anm7710.dat, bloque 0 plano 0.
- JP: そのまましばらくお待ちください. EN: Please wait a moment. ES: Por favor, espere un momento.
- No corresponde a Confesión (atlas 235). Se descarta la imagen generada anteriormente.
- Ilustración limpia aportada por el usuario, SHA-256 529ffdbf39e6372f8abdd0e3b765e811d4fe2d1de7527408e1fa40521176c18f. Se utilizó solo para reconstruir el rectángulo (8,104)-(249,119), con registro afín y ajuste cromático; texto rasterizado con Pillow/DejaVu Sans Condensed Bold, contorno claro. Cuantización al CLUT original de 256 entradas; no hay generación por IA. El ajuste cromático y la tipografía son decisiones de edición.
- 256 x 128, 8 bits, swizzle nativo. Mismo tamaño 32768 B. Transparencia idéntica. 3127 índices/bytes cambiados; cero fuera del rectángulo; 3 planos vecinos y CLUT intactos. Ida/vuelta del swizzle exacta.
- PNG local Atlas22_ES_nativo.png SHA-256 3888b6c5cba35f2f7ebb23ef7cbb53fa78627a7f4665fb1e50d6ca83d1b1e410. No se publica arte comercial.
- Delta reversible: overlay.json; zlib SHA-256 1bc2c72f33bbbdee8d53f763468d9eedc43785d5d518eb59c6933631052ea572; manifiesto local SHA-256 14318744a56a08faab44d13c26760118009039f1fbcbe27479e2e4055b53d608.
- Prueba local real sobre copia de 854360064 B de ISO JP original: SHA-256 original afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55; salida aislada 4b5988098e4290dfbcf8112d10e7af5c58dacd074f068abdc0d5b7e9413b6f5c. Comparación completa de bytes: solo 3127 cambios dentro del plano. Aplicación con comprobación de preimagen y lectura posterior, idempotencia, rechazo de corrupción y recuperación de hash completo comprobados localmente.
- stage_layer.py: candidato para capa de staging privada, búsqueda del miembro en NISPACK y protección por hash. No es un parcheador distribuible independiente.
- PPSSPP 1.20.4: se extrajo la AppImage y se verificó el ejecutable con --help. Dos intentos de inicio fallaron antes de cargar ISO por inicialización SDL/PulseAudio; no se certifica arranque ni visualización.
- Bloqueo acumulativo: no se dispone de la ISO P14 completa ni de sus binarios base necesarios para reconstruirla. No se altera engine.go ni el ejecutable acumulativo existente hasta probar la capa en staging P14/P15 y confirmar el resultado. No se afirma integración acumulativa ni aprobación visual.
