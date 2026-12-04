# V86 — Certificación semántica contextual, lote 01

## Base y alcance
Base V85: blob 75cd83a9e2c13083845a944d09bdf77113d6100b. Original JP: blob 432745937bc609b6cb23f56b2adc2e2eda58ac2f. V86: blob 6643a9668df9b9a3f0b751085b2d3c05880724df, commit 27cce6bcab1db00b3b1c69ae0e578eb704452b56.
Se inicia un registro separado del filtro de 201 alertas V82–V85. Se cotejaron 47 bloques completos: los primeros 31 (posiciones 1–31, numeración desde uno) y 16 bloques argumentales seleccionados (posiciones 116,147,149,150,151,181,222,244,251,319,320,322,323,324,357,394). Se consultaron parcialmente otros bloques, excluidos del conteo. Además, lectura contextual inicial de los campos 0–43 de base/InProgramTxtDB.dat en C V85 (44 campos); no se alteró el sistema. Estos números son cobertura de lectura del nuevo lote, no certificación exhaustiva ni acumulación de revisiones anteriores. Siguiente lote lineal: posición 32, evento 121.

## Cambios
| Evento / recurso / registro / offset | Justificación |
|---|---|
| 101 / talk01_jp.dat / 920 / 0x29CEB | イケニエ designa víctimas ofrecidas como sacrificio, no cualquier sacrificio personal. Se precisa la objeción moral de Adell. |
| 115 / talk01_jp.dat / 956 / 0x2FF64 | 二人だけじゃ心もとない: se explicita el riesgo de que Adell y Rozalin viajen solos, motivo por el que Papá contrata aliados. |
| 2002141 / talk01_jp.dat / 369 / 0x15DD4 | 違うだろ: se conserva la respuesta tentativa de Adell a la explicación metanarrativa sobre su condición humana; no se convierte en una certeza. Variante 370 sin respuesta, intacta. |
| 402 / talk04_jp.dat / 922 / 0x2A32B | 実の娘 es hija biológica; se conserva como afirmación de Tink, no como hecho certificado. 一応 no equivale a «también». |
| 702 / talk07_jp.dat / 922 / 0x29E86 | Cuatro atribuciones del extractor a Yukimaru se sustituyen por «Ninja desconocido [atribución contextual]». En evento 1009 Fubuki confiesa expresamente que atentó contra Rozalin en el coliseo (拙者だ). Se conserva la pregunta de Rozalin sobre Yukimaru y no se anticipa la revelación. El rótulo JP extraído no se modifica. La identidad argumental se resuelve; presentación y rostro siguen sin comprobar en emulador. |
| 1009 / talk10_jp.dat / 936 / 0x2C3DC | 同郷 indica procedencia de una misma tierra, no necesariamente pertenencia al mismo clan. Se conserva la hipótesis. |
| 1102 / talk11_jp.dat / 922 / 0x29C2D | Se restablece la misma distinción en la escena del remedio universal. El evento 802 ya decía «compatriota» y no se modifica. |

## Continuidad argumental
- 101/102/103: contrato de invocación, diferencia entre tréboles de tres y cuatro hojas, imposibilidad de anular el contrato sin la vida de su titular. No anticipar el significado de las marcas.
- 310/402/404/405/406: desconocimiento de los padres, promesa y familia afectiva frente al parentesco biológico. No sustituir las creencias de los personajes por hechos retrospectivos.
- 505/705/1303: flauta mágica y ayuda de la mujer enmascarada; mantener su identidad oculta y el carácter no explicado de su ayuda. El radar de demonios en 705 conserva la pista sobre Adell.
- 702/802/1009/1010/1101/1102: ataque del coliseo, confesión de Fubuki, venganza y distinción entre origen y pertenencia al clan. Se conserva la incertidumbre de los personajes y el orden narrativo.

## QA reproducido tras publicación en main
- 12529 líneas en V85 y V86; 1704 cabeceras idénticas.
- 1704/1704 correspondencias posicionales de ID, archivo, registro y offset con JP.
- 407 coincidencias del filtro de símbolos especiales y formatos printf reconocidos, en idéntica secuencia V85/V86. El filtro no equivale a validación del formato binario.
- 10 líneas del cuerpo modificadas (221,374,544,1663,2587,2589,2591,2600,3597,3644) en 7 bloques; una línea adicional actualiza el título V36 a V86. El preámbulo histórico no se reescribe.
- Paquete de sistema vigente: A1, A2, B V80 y C V85; no se crea una versión de sistema innecesaria.

## Pendientes
47/1704 bloques (2,76 %) y 44/6108 campos (0,72 %) cotejados en este nuevo registro; no se certifican porcentajes integrales. Restan 1657 bloques y 6064 campos fuera de esta cobertura. La confirmación visual de Casera y de las atribuciones pendientes, reinserción, certificación binaria y pruebas PPSSPP continúan abiertas. No se modifica ISO, EDAT ni archivos JP. No se reabre artificialmente el conjunto de 201 alertas ya cerrado.
