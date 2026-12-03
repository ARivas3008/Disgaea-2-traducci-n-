# V8 — Verificación de la certeza narrativa contra la ISO japonesa

## Resultado

De 1092 registros EXTRA, 1090 tienen certeza temática narrativa alta (99,82 %) y 2 mantienen certeza media (0,18 %). Se revisaron los 35 pendientes de V7 y se promovieron 33. La certeza alta por familia binaria no significa que se hayan demostrado todos los mapas, interlocutores o condiciones de ejecución.

## Evidencia original

ISO japonesa suministrada. Se extrajo SCRIPTPACK.DAT y se descomprimió START_JP.LZS. Se recuperaron talk00.dat (1988 registros, segmento de archivo con relleno, SHA256 d3baeadd8b8e34143092ce88251d668910d9649d5fb11c7d6cc75a67a571f892) y talk01_jp.dat (970 registros, SHA256 45950b132a7e1948c865867565120e0b02974bc81d130f41e9f52f43bee743af). Formato de registro: cabecera de 8 bytes, tabla de registros de 32 bytes; posición de datos = 8 + N*32 + desplazamiento relativo. Los 35 IDs, índices y offsets coinciden con el mapa V7. Se conservan prefijos SHA256 de bloques y longitudes en REVISION_BINARIA_V8.tsv.

- 26 comentarios: familia binaria 4500001–4500030; cuatro miembros declaran Mundo de los Objetos, grupo contiguo entre retorno y encuentros. Certeza alta por agrupación, no prueba individual de ubicación.
- 4700001: selector 4700000, registro 1381 de talk00.dat.
- 2002665: selector 2002075, registro 216 de talk01_jp.dat.
- 2002601 y 2002602: selector 2002600, registros 226–227; relación contextual con el herrero.
- 2002415: coincidencia con Gonzales del coliseo en CM62B del game script inglés.
- 2002416 (dos registros): variantes consecutivas con palabras de condición 601–699 y 701–799; semántica exacta pendiente.

## Dos incertidumbres que no deben ocultarse

1. 2002656, registro 59, offset 0x8EAD: respuesta de Prinny, rostro 2070. Está entre una introducción a la Asamblea de Objetos y el menú de la Asamblea Oscura. No se determinó a cuál corresponde.
2. 2002480, registro 189, offset 0x10A42: reprensión del mismo rostro 2070; está junto al hospital, pero no hay evidencia concluyente de que active ese servicio.

No se localizaron llamadas directas opcode 0c a esos dos IDs en las tablas talk inspeccionadas. No se ha interpretado toda la máquina de scripts. PPSSPP 1.20.4 se extrajo y se intentó ejecutar con Xvfb y renderizado software; falló durante inicialización SDL por conexión a PulseAudio, incluso al solicitar audio dummy. No se ejecutó una partida ni se verificaron escenas. No se modifica ningún guion original ni la ISO. La numeración V8 corresponde a este nuevo mapa de confianza; no significa que esté completada la fase general de activación de eventos.

## Archivos

- Mapa V8: 0113564d0557409907d1bc3a4dc6155aed85952c
- Auditoría: d6cdd1f0a745f845473af3136a2e56232d93080b
