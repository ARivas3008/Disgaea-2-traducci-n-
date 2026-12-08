# RC11U — gráficos de capítulos (desarrollo, no distribución)
Base: RC11T commit 04bfb06bf8c4a739c6ffa8f87f9121340217e0e1. Nueva rama independiente: no se ha sustituido RC11T ni el maestro.

## Prueba local ejecutada
- ISO original completa, 854360064 bytes, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.
- TXPPACK.DAT: 13 carátulas de Adell y 4 de Axel reconstruidas siguiendo los títulos de releases/QA_CARATULAS_V93_U07.json. Dimensiones 480x170, cabeceras, paletas y alpha sin cambios; píxeles fuera de rectángulo intactos. Tipografía aproximada y pequeños rastros claros de la restauración de fondo en algunas portadas, no certificadas visualmente.
- Cierre histórico 終劇 -> FIN: anm8448.dat/block5/plane0, offset 591402480, 8192 bytes. Reutilización exacta del delta de ANM03; composición en juego aún sin probar. No demuestra todos los cierres ni los rótulos de noticieros.
- 18 rangos sin reubicación, 91046 bytes modificados (88868 de carátulas y 2178 del cierre). Reversibilidad de carátulas y hashes individuales verificados. Generación repetida con el mismo SHA-256 del manifiesto.
- ISO diagnóstica exclusivamente gráfica: SHA-256 5e70b18d9afdea335768b8461fd9a56dbb261432eb4730965bcd0fcfa9411296.
- Manifiesto chapter_overlay.json SHA-256 8c1c71c0ad0a6131c8efb326f09a4f77fc48677b923144150dba77917376185a (148468 bytes).
- Aplicador Go compilado con un harness local; aplicación sobre copia original y segunda aplicación idempotente: mismo SHA-256 que el aplicador Python. El código del motor invoca la capa tras applyFontISO, antes de publicar la salida temporal. No se compiló ni ejecutó el parcheador completo.
- PPSSPP 1.20.4: AppRun falla al inicializar PulseAudio; ejecución directa con loader y directorio de assets registra Booted, pero pantalla negra. No se observó ninguna carátula o cierre en partida. Falta comparación control original y candidata acumulativa.
- EXE RC11T anterior localizado en Library pero no se autorizó materialización de sus bytes; no fue posible recuperar los assets embebidos/base acumulativa. No se certifica reinserción sobre RC11T. No se editaron START, diálogos, fuentes ni DLC en la prueba gráfica.

## Reconstrucción
Python con Pillow 12.3.0, NumPy 2.3.5, OpenCV 4.13.0. DejaVuSerif-Bold.ttf SHA-256 aac3f559445d23f0f567a243f91f3f6ad6cb4b5cafa1521a3479fffe0637f0bd.
```sh
python rom_hacking/v94_rc11u_chapters/chapter_overlay.py original.iso salida_rc11u
```
Para la compilación interna, añadir salida_rc11u/chapter_overlay.json a patcher/windows/assets/ junto con los assets originales RC11T; el manifiesto se fija por hash. No entregar un script ni exigir dependencias al jugador. No distribuir ISO. Liberación bloqueada hasta recuperar la base acumulativa, probar los conflictos y verificar inicio/cierre en juego real.
