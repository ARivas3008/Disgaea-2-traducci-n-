# A09AR — diagnóstico acumulativo, no aprobación de publicación

**Incidencia:** en PPSSPP 2.x Android, ISO, el usuario informa que la introducción funciona pero los vídeos de la Asamblea Oscura terminan aproximadamente a los cinco segundos. La ISO japonesa sin parche reproduce los anuncios completos en ese mismo dispositivo. El fallo persiste tras A09AQ.

## Evidencia
- MOV00 y MOV01–07 llaman al mismo reproductor 0x08846d9c mediante el wrapper 0x089612b0. No hay dos decodificadores; el contexto de entrada de la Asamblea es distinto del arranque.
- El reproductor recibe la autorización de salto de 0x08846ed0. La rutina 0x08849030 detecta flancos ascendentes de botones con máscara 0xf001 (Select, botones de cara); al detectar uno escribe 10 a 0x08bb74cc. El contador 0x08bb74a0 registra fotogramas presentados.
- La anterior prueba real de voto de MOV05, en Linux con PPSSPP 2.0.2 y guardado del usuario, alcanzó 940 fotogramas y la bandera de salto fue cero. Esa prueba no reprodujo el corte Android. No existe evidencia de que el archivo PMF tenga un final a cinco segundos.
- Ensayo controlado en PPSSPP 2.0.2 Linux: desde fixtures privadas derivadas de una transición real post-voto, se seleccionó el índice de vídeo y se inyectó Círculo a los cinco segundos de tiempo emulado. AQ termina MOV01/MOV05 sin alcanzar el PTS final de audio. AR completa MOV01–07 bajo la misma entrada. No constituye una reproducción del error Android ni prueba que su dispositivo esté enviando esa entrada.

## Aislamiento de variable
A09AR cambia una única ventana de 36 bytes (28 bytes efectivamente diferentes) de EBOOT.BIN. Selecciona 1 solo si índice de vídeo == 0 y la autorización original es distinta de cero (el único llamador usa 1). La introducción conserva la posibilidad de saltar; temporalmente no se permite saltar voluntariamente anuncios. No se recomprime PMF, no hay cambios en textos, DLC, música, gráficos o estructuras de ISO. Verificación VCDIFF contra ISO japonesa completa y comparación con AQ fuera de la ventana.

## Catálogo de vídeos principales
| Archivo | Duración | Descripción |
|---|---:|---|
| MOV00 | 110 s | Introducción animada de Disgaea 2. |
| MOV01 | 100.1 s | Escena animada adicional con Laharl, Etna y Flonne. |
| MOV02 | 168.1 s | Infinite Loop, novela visual, posesión y bucles temporales. |
| MOV03 | 97.1 s | Prinny: Can I Really Be the Hero?, plataformas y dulce definitivo. |
| MOV04 | 117.4 s | Musō Tōrō, novela visual sobrenatural desde era Heian hasta la actualidad. |
| MOV05 | 31.4 s | Hayarigami, aventura de terror e investigación policial. |
| MOV06 | 298.3 s | Disgaea 3, tráiler de combate y mecánicas. |
| MOV07 | 13.5 s | Hayarigami 2, anuncio breve. |

## Prueba Android
Aplicar A09AR a JP original; no sobre AQ. Usar guardado normal, conservar 18 DLC actuales, ejecutar MOV05 y MOV07 primero, sin tocar pantalla tras la confirmación. Si completan, implementar una protección de liberación de botones y restaurar salto deliberado. Si no, capturar estado inmediatamente después del corte para inspeccionar bandera 0x08bb74cc, fotogramas 0x08bb74a0 y ruta de salida; diseñar control A/B con PMF originales. No se confirma reparación mientras no haya evidencia del dispositivo. Esta rama registra diagnóstico no aprobado.

## Resultados finales A09AR
- Prueba de arranque real sin savestate: MOV00 llega a PTS de audio 10007420 y termina. Con Círculo voluntario a los 20 segundos, se interrumpe antes del final. La posibilidad de salto de la introducción se conserva.
- 7/7 vídeos adicionales completan con Círculo inyectado a los cinco segundos, a diferencia de AQ bajo el control de prueba.
- Xdelta acumulativo verificado: SHA-256 8c9bc985e3264ab41508b83f3395ce1f13258b923c2b18d71302bdfa87fc44c7, 89207415 bytes.
