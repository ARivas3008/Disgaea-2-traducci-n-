# V82 — Concordancia semántica: continuidad de referentes (lote 2)

Base V81: d8e18ac0704a7f90bd985bb9e7836ac864971b66. Fuente JP: 432745937bc609b6cb23f56b2adc2e2eda58ac2f. Guion publicado: 184dc64b9a9c41d89466c8998333f7f5bd876846. Se mantienen las decisiones V80/V81 y los cuatro archivos de sistema V80. No se modifica el original JP ni la ISO.

## Métodos y cobertura acotada

- Se vuelve a leer el guion JP/ES completo (1704 registros por versión).
- Barrido de parentesco, identidad y relaciones sociales: 147 coincidencias término/bloque y 13 alertas. Las nueve alertas de 弟 eran compuestos 師弟 o 弟子, no hermanos. Las otras cuatro corresponden a madrastra (義理の母親, 612), mocosa (小娘, 803) y ama (ご主人様, 104 y 2002163). Se conservan sus referentes.
- Barrido de deícticos y referencias personales/temporales: 88 coincidencias término/bloque y dos alertas. 2002814: あの子たち se recupera mediante el sujeto elíptico plural de «¿Serán también…?», con antecedente explícito en la frase anterior. 2681021: 奴ら designa plural, お前 cambia a interlocutor singular; se corrige «ustedes» a «tú». Se resuelven las 15 alertas de ambos barridos, no se certifican todas las ocurrencias internas de cada bloque.
- Contraste transversal adicional del catálogo V80: 1464 pares JP/ES únicos con cadenas JP de al menos cuatro caracteres y ES de al menos tres; 1749 coincidencias término/bloque y 213 alertas iniciales de ausencia literal en el bloque normalizado. Este filtro no determina el referente: incluye homónimos, plurales, paráfrasis, inversión del orden, artículos, signos y variantes de registro. No se declaran resueltas todas esas alertas.
- Cotejo contextual de escenas 1303–1310: se preservan la identidad de los dos Zenon según lo que conocen los interlocutores, el recuerdo de la flauta de la caverna, el sacrificio de Axel y el vínculo Yukimaru/Fubuki. No se convierten voces inferidas en identificaciones confirmadas.

## Cambios publicados

| Evento | Referente | Decisión |
|---|---|---|
| 118 | Aliados de 115, ファイター・赤ドクロ・ヒーラー; レディファイター | Luchador, Calavera roja, Curandera y Luchadora según catálogo V80; se mantiene Maga azul o verde. |
| 2002716 / 2003717 | ファイター como discípulo en Extra Gain | Luchador, no Guerrero; ambos modos. |
| 1405 | 宇宙最強魔王, Zetta | más fuerte del universo; cuatro líneas, incluido el epíteto abreviado. |
| 2691011 / 4603020 / 2002621 / 2002623 / 2002625 / 2002627 | Nijiranger | nomenclatura V80 en incorporación, petición de ayuda y cuatro epitafios. |
| 2681021 | お前 singular frente a 奴ら plural | «alumnicidas como tú»; se conserva el plural de la frase anterior y el juego de palabras. |

Variantes preservadas: 119 y 2002086 (encargado del Mundo de los Objetos refiere al mismo guía, sin cambio de identidad); 2002164 (bar donde me estafaron / bar de estafadores); 1428 (discípula de Etna, vasalla de Rozalin y aspirante a cocinera de Laharl, relaciones distintas). La paráfrasis no requiere uniformidad literal.

## QA

Relectura de main: 12529 líneas, 1704 cabeceras idénticas, secuencia de controles especiales y formatos printf reconocidos idéntica. Exactamente 14 líneas modificadas: 785, 4785, 4787, 4793, 4794, 6176, 6188, 7206, 9257, 9268, 9279, 9291, 9859, 10767. Se preserva encabezado histórico del guion. Sin cambios a datos de sistema, offsets, JP, audio, imágenes, ISO ni EDAT. Sin ejecución del emulador.

## Estado y límites

15/15 alertas de los dos barridos acotados resueltas. 14 líneas nuevas modificadas, además de las 2 de V81. No se ha completado la revisión humana por unidad semántica de todos los 1704 eventos y 6108 campos, ni las 213 alertas transversales del catálogo. El corpus recuperado tiene secciones de diálogo y atribuciones aún no confirmadas. Por tanto la certificación universal sigue abierta; no se extrapola el 100% de alertas resueltas al 100% semántico del juego.
