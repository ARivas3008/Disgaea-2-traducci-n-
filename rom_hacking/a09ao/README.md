# A09AO — validación independiente del banco de TALK

**Candidata experimental acumulativa**, basada en A09AN autenticada. Aplicar xdelta a la ISO japonesa original ULJS00183 (no a A09AN). Los 18 EDAT A09AN se conservan sin cambios; no se modifican gráficos, música, traducción ni datos de personajes.

## Hallazgo

El evento 2614001 de `talk00.dat` apuntaba en A09AL a las filas 1223, 7631 y 6382. Las líneas incorrectas de la captura corresponden a 1224 y 1225, filas vecinas sin relación narrativa. El texto maestro no es la causa. A09AN ya reemplazó este grupo por cuatro filas inline en dos páginas, tanto en la ISO como en las cinco variantes START de DLC. El usuario confirmó A09AN, partida normal y los 18 DLC A09AN. Por ello el origen exacto de la persistencia visual de ese caso aún no está demostrado; no se atribuye al savestate.

El lector nativo anterior aceptaba un seek simplemente no negativo y una fila de 128 bytes bien formada, aunque perteneciera a otro índice. A09AO exige coincidencia exacta de posición de 64 bits, etiqueta de identidad del índice en el relleno no utilizado, marcador y terminador acotados. Si falla, reabre y prueba una vez más; si persiste, devuelve `?` y aumenta un contador, nunca acepta una fila con identidad ajena. Se preservan el formato del token, los 124 primeros bytes de cada fila, su contenido y la continuación nativa. No se altera START ni los DLC.

## Pruebas y alcance

- 10.640 filas etiquetadas, sin alterar el texto; 47.752 referencias auditadas en 18 tablas de ISO, 17.523 pares con índices no consecutivos (no son por sí mismos errores). Se auditaron las 5 variantes START únicas correspondientes a los 18 EDAT.
- Emulación de instrucciones MIPS de las 10.640 filas; fallos inyectados de posición, lectura de vecino, longitud, marcador y terminador, además de reintentos. Ver `A09AO_MIPS_QA.json`.
- PPSSPP 1.20.4, ejecutando la rutina real en un arnés de arranque diagnóstico: 5 filas correctas, incluidos los 3 IDs del caso, y un caso deliberadamente incorrecto rechazado. Esto no es una prueba visual de la escena de Asamblea. Ver `A09AO_NATIVE_QA.json`.
- Arranque con los 18 EDAT instalados: se encontró en RAM la tabla TALK00 exacta y el evento correcto, no el triplete antiguo; contador de errores cero durante el muestreo observado. No se verificó la pantalla concreta de la Asamblea en una partida normal. Ver `A09AO_GAME_QA.json`.
- Reconstrucción completa sobre ISO JP original: todos los bytes fuera de las modificaciones previstas son idénticos a A09AN. Ver `A09AO_QA.json`.

## Hashes SHA-256

- ISO original: `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`
- ISO A09AN: `ed3fd116e8c9ee7978cebc0350b940bd891e1707c05caa87e7169e0bbf33622c`
- ISO A09AO: `9722e1bce7f5d936204057b9aca8b736100dbd63546d060a0a37cdc2d8d4166e`
- xdelta A09AO: `57eda702fb9993e1b7752c5f8fdd8f33af0017775a9fafebbeb6397cc1cde308` (89.206.270 bytes)
- ZIP 18 DLC A09AN: `07018331dea16e3b5a480b0968ae6b71007b566f9bdee722188365af24f4823e`

## Reproducción

Los scripts se ejecutan en la misma estructura de trabajo de A09AN (con las dependencias anteriores: `build_a09an.py`, `disk_bank.py`, `native_b.py`, `test_asm.py`, archivos `JP.iso`, `A09AN.iso`, xdelta y DLC A09AN en `out/`). Los scripts de QA del emulador se ubican bajo `runtime/`, con el lanzador y las dependencias de PPSSPP. No se publica material original del juego, ISO completa, EDAT o estados de usuario en GitHub.

La prueba pendiente es reproducir el evento concreto de la Asamblea en la versión A09AO; si persiste, tomar un savestate recién generado con A09AO justo antes del diálogo para inspeccionar la ruta efectiva de renderizado.
