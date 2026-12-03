# V9 — Cierre de certeza temática narrativa

Fecha: 2026-12-02. Se han resuelto los dos casos de certeza media de V8 mediante la inspección de los recursos originales japoneses y del ejecutable MIPS cargado por PPSSPP 1.20.4. La métrica histórica de categoría narrativa (no solo el tema textual) queda en 1092/1092 altas. No significa validación dinámica completa de eventos ni traducción final.

## 2002480 — Hospital de la Tierra de los Shura

- talk01_jp.dat, registro 189, offset 0x10A42, rostro 2070.
- script00.dat: tabla de 5435 entradas; offsets desde byte 4, IDs desde 4+4*N, datos desde 4+8*N. Evento de inicialización 201599, índice 52, comienzo 0xCC48.
- En 0xCCB9: `F5 02 00 30 8E 1E`. El ID se codifica en tres bytes little endian; el campo anterior identifica ranura 2. El mismo bloque contiene ranura 19 con 2002420 (bienvenida explícita a 修羅の国) en 0xCEB3.
- En 201699 (0xC36F), 201799 (0xCA37) y 201499 (0xD299), la misma ranura 2 recibe el evento 2002055: selector de hospital ordinario, con registros que remiten a 2002056 y 2002057. El diálogo 2002480 y el saludo de hospital 2002057 tienen el mismo final de servicio `03 0B 0D 0E 03 FF 0B 00 00 00`.
- Clasificación: TIERRA_SHURA / HOSPITAL_PRINNY. No se ha ejecutado esa interacción concreta.

## 2002656 — Variante de Asamblea del Prinny de Shura

- talk01_jp.dat, registro 59, offset 0x8EAD, rostro 2070.
- Tras iniciar PPSSPP, se inspeccionó la RAM del PSP (base 0x08000000). El ejecutable original contiene un selector de tres saludos que llama a la misma rutina 0x08890750. Valores de a1:
  - 0x08943DE0: `34458EE0`, precedido por `3C02001E` en 0x08943DD8: 0x001E8EE0 = 2002656. Se selecciona cuando la consulta de 3412 devuelve 1.
  - 0x08943E1C: `34458EDF`: 2002655, saludo explícito de Asamblea de Objetos. Se selecciona si no se tomó la rama anterior y la consulta de 3413 devuelve 1.
  - 0x08943E40: `34458C66`: 2002022, saludo explícito de Asamblea Oscura, rama restante.
- El control de la rama se encuentra en 0x08943DC0–0x08943E50, tras la comprobación de 1520 en 0x08943DA4–0x08943DBC.
- Corroboración del contexto: script00.dat, evento 52, offset 0xBCAB (campo de indicador 3412), seguido por `0A 00 01 00 2C 33 75 21 7F 13 03 09`: mapa 0x7533 = 30003. DUNGEON, registro 2 (registro de 80 bytes desde cabecera de 8), nombre プリニー駐屯地 (guarnición de Prinnies), código 30003 en offset de registro +22.
- Clasificación: ASAMBLEA_OSCURA / VARIANTE_PRINNY_SHURA. El selector prioritario se asocia a la guarnición de Shura. No se presume que toda combinación de indicadores sea mutuamente excluyente ni se declara reproducción de la escena en partida.

## Reproducibilidad y límites

SHA256 de fuentes inspeccionadas:
- talk01_jp.dat: 45950b132a7e1948c865867565120e0b02974bc81d130f41e9f52f43bee743af
- script00.dat: abe4cacbe51ac9fc4bce8ace3758595bed0b3e2e5d79bd19cde3b48b693f01c8
- DUNGEON: d1ae8476d7f8fa7d55b638876998a5f7ded13df7a6d3cb4661040fa64f27fd1d
- Captura RAM 32 MiB: f8a71bd9390bb1f9249aca9d9cfa6f044d10eb776200185dbb9ce95be730b59d (captura de sesión, variable entre arranques).

Se solucionó el bloqueo de audio modificando exclusivamente la configuración de la AppImage extraída (SDL_AUDIODRIVER=dummy); PPSSPP inició la ISO japonesa y reprodujo la introducción. No se alteró la ISO, los guiones ni el binario del juego. La comprobación del selector es estática sobre el ejecutable cargado, no una observación directa de ambos eventos en pantalla. No se distribuyen binarios ni volcados de RAM.

## Verificación de mapa

{"count":1092,"width":[33],"unique":1092,"high":1092,"diff":0,"jpMismatch":0,"esMismatch":0}
Mapa V9: 32ba00d129946f34f499fd943040ebd5a374797e. Los otros 1090 niveles de confianza se heredan de V8; no se reauditaron en este lote. V9 se refiere a la revisión de clasificación, no al cierre de reinserción o pruebas de juego.
