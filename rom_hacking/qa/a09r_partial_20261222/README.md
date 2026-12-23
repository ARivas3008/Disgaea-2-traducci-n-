# A09R — acumulativo experimental parcial (22-12-2026)

Continuación de la A09Q, con prioridad de diagnóstico: sonido, tipografía, HUD/Adell, nombres, paginación y gráficos japoneses. No es una versión integral aprobada.

## Sonido
Se compararon ambos bancos de sonido japoneses de la ISO limpia con A09Q: son idénticos byte por byte. En PPSSPP 1.20.4 se arrancó la ISO limpia y A09Q, se capturó PCM no silencioso y se cargó una partida normal de A09Q hasta la aldea. El savestate aportado no es compatible con este emulador. No se comprobó la entrada y salida completa de combate; la existencia de PCM no demuestra corrección de los efectos, música ni sus transiciones. No se modificaron los bancos ni el motor de sonido.

## Cambios instalados
- ISO: restaura la corrección Directora → Director de dos rótulos traducidos; edición nativa de índices en las dos regiones exactas, conserva paleta, dimensiones y UV. Se comprobó que todos los bytes fuera de los dos rangos coinciden con A09Q; no se regeneró ningún gráfico con IA.
- DLC: corrige una regresión estructural A09Q. Se retienen la eliminación de duplicación inglesa y el término Conejo ya introducidos desde A09M, pero se repone la alineación de 16 bytes al final del último registro terminado de talk00.dat. El START descomprimido, su extensión comprimida, cada desplazamiento/tamaño de miembro y el tamaño EDAT coinciden exactamente con A09M. Se verificaron las cinco variantes que cubren 18 DLC por reconstrucción exacta y CRC ZIP. No se certificó su ejecución.

## Pendientes
- Sonido: reproducir y aislar el fallo mediante pruebas de transiciones equivalentes en la fuente y el parche.
- Tipografía: siete mayúsculas acentuadas tienen cuerpo desplazado verticalmente; la celda de 14×14 no admite simultáneamente 12 filas del cuerpo y dos del acento en el alineamiento convencional. No se introdujo una reducción del cuerpo ni un cambio no validado en la rutina de dibujo.
- HUD de Adell: observado un campo adyacente al nombre, sin identificar su semántica ni comprobar la misma escena original; no se borró un valor legítimo por error.
- Nombres: sólo quedan certificadas las dos correcciones adicionales arriba descritas y los cambios A09Q previos; falta revisión global.
- Paginación: falta reproducir las páginas consecutivas y validar anchos/control de salto en ejecución.
- Gráficos japoneses: dos cartelas observadas aún no identificadas inequívocamente. No se modificaron texturas al azar.

## Reproducción
Preparar las dependencias e insumos descritos en la QA A09Q, con la A09Q exacta dentro de deliverables/, y copiar los scripts A09R a un directorio hermano a09r_work/. Desde la raíz:
```sh
python a09r_work/repair_dlc_alignment.py
python a09r_work/fix_credit_names.py
```
El XDelta de ISO se aplica directamente al original japonés limpio. El ZIP DLC contiene diferenciales desde los 18 archivos A09M exactos, no desde la edición japonesa original ni A09Q. Ver MANIFIESTO.json para las variantes y hashes; en cada caso escoger el delta asociado al archivo fuente. Los dos artefactos fueron validados estáticamente.

Para reproducir la captura PPSSPP Linux SDL fuera de pantalla, compilar `gcc -shared -fPIC -O2 -o headless_capture.so headless_capture.c -ldl`. Usar el ejecutable SDL del AppImage extraído mediante su cargador y biblioteca empaquetados, `LD_PRELOAD` con la ruta absoluta a la biblioteca de captura, `SDL_VIDEODRIVER=offscreen SDL_AUDIODRIVER=disk SDL_DISKAUDIOFILE=/ruta/audio.raw`, `CAPTURE_DIR` existente y `CAPTURE_COMMAND` a un archivo temporal con tres enteros SDL (scancode, keycode, duración ms). Aislar XDG_CONFIG_HOME/XDG_DATA_HOME por versión. Los fotogramas y el PCM son evidencia local privada, no se distribuyen. Las métricas están en QA_RUNTIME.json. No extrapolar al funcionamiento completo.

Se publican únicamente scripts, manifiestos de verificación y documentación. No se suben ISO, EDAT, audio, imágenes comerciales ni savestates.
