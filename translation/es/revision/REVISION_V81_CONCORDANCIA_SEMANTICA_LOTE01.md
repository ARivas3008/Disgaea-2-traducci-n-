# V81 — Concordancia semántica de menciones indirectas (lote 1)

Base V80: edb64fb2442eba9f2bd92d07537738c842140d91; fuente JP: 432745937bc609b6cb23f56b2adc2e2eda58ac2f; guion V81: d8e18ac0704a7f90bd985bb9e7836ac864971b66. Se preservan las 54 reglas centrales, 17 variantes contextuales y decisiones V80; no se alteran nombres del catálogo ni atribuciones de hablantes. Se contrastaron las 1704 cabeceras por ID/recurso/registro/offset y se leyeron las 6108 filas de sistema V80 (A1 2261, A2 1292, B 1450, C 1105). No se confunde lectura automatizada con certificación semántica.

## Barrido de candidatos

Coincidencias término/bloque narrativo: 606 (pueden solaparse). 602 detectaron una forma española compatible por búsqueda en bloque; cuatro alertas revisadas individualmente. No es una medida de cobertura de todas las menciones indirectas, ni garantiza que cada ocurrencia dentro de un bloque tenga su referente correcto.

| JP | Bloques | Alertas |
|---|---:|---:|
| 魔王神 | 14 | 0 |
| 仮面の女 | 13 | 0 |
| 仮面の男 | 13 | 0 |
| カエル | 11 | 0 |
| 四つ葉 | 2 | 0 |
| 三つ葉 | 1 | 0 |
| 本当の両親 | 3 | 0 |
| 師匠 | 3 | 0 |
| 雪一族 | 7 | 0 |
| ニセモノ | 15 | 0 |
| 暗黒議会 | 30 | 0 |
| 魔界裁判所 | 122 | 0 |
| アイテム界 | 66 | 3 |
| ダークヒーロー | 55 | 0 |
| 仮面 | 21 | 0 |
| 父上 | 58 | 0 |
| 兄ちゃん | 70 | 1 |
| 姫様 | 61 | 0 |
| 魔神の爪 | 5 | 0 |
| 小悪魔の付け爪 | 1 | 0 |
| 世界で一番強い | 6 | 0 |
| 一族の仇 | 9 | 0 |
| 召喚の儀式 | 3 | 0 |
| 契約 | 17 | 0 |

Patrones con cero resultados: 暗黒ヒーロー, 暗黒英雄, 偽モノ, 偽者, 召喚契約, 召喚の契約; no se contabilizan como evidencia de concordancia.

## Resolución individual

- 3033104, talk00.dat, registro 1334, 0x29F34: アイテム界 → Mundos de los Objetos; plural válido.
- 3033110, talk00.dat, registro 1340, 0x2A34A: misma variante plural; conservar.
- 2002039, talk01_jp.dat, registro 114, 0xD4FD: アイテム界 → sus mundos; anáfora recuperable de objetos raros y legendarios, conservar.
- 2003077, talk17_jp.dat, registro 99, 0x61DA: お兄ちゃん omitido como tratamiento familiar; añadir «Hermano,» conservando rostro 2982 y atribución no identificada. Contexto 2003074–2003078 vincula al hablante con Axel y el recuerdo vendido.
- 910, talk09_jp.dat, registro 938, 0x2CC34: 負けちゃった tiene sujeto elíptico; V80 «han perdido» invierte el resultado. V81 «he perdido». Evento 909 establece que el grupo combate a los Prinnies y recibe la garra si gana; 910 muestra a Etna entregándola y a los Prinnies temiendo las consecuencias.

Se contrastaron además las alusiones ニセモノ en 15 bloques: no se equiparan al impostor Zenon las uñas falsas de Etna (910, 1001), la falsa protagonista (1806), el falso héroe (2650301), el equipo falso (2650901) ni la impostora del DLC (1465). Se mantiene la ambigüedad deliberada y las creencias de cada personaje. En 1302 no se sustituye «mi padre» por la identidad definitiva; en 910/1001 se preserva la anáfora de la garra falsa; en 404–406 se distingue padres actuales y verdaderos padres sin introducir revelaciones.

## Sistema

62 coincidencias término/fila con los patrones seleccionados (魔王神 4, カエル 5, 師匠 4, 暗黒議会 8, 魔界裁判所 2, アイテム界 25, ジオパネル 2, ジオシンボル 12); 2 alertas por segmentación, ambas resueltas al leer campos vecinos:
- base/zukan.dat registro 6 campos 7–8 offsets 0xA47/0xA74: «registros de la Asamblea Oscura» dividido entre campos.
- base/zukan.dat registro 27 campos 7–8 offsets 0x2A1B/0x2A48: «ranas que sufrieron una mutación» en el campo siguiente. Se preserva.
No se modifican archivos de sistema.

## QA de publicación

12529 líneas en V80 y V81; 1704 cabeceras idénticas; secuencia de los controles ￥＄＃§㍉ωξ〃ДжπεΞЭ☆△○× idéntica; exactamente dos líneas modificadas (3315 y 10147). No se cambia el encabezado histórico V36 para conservar el resto del archivo byte a byte lógico, salvo esas líneas. Sin reinserción en ISO ni PPSSPP.

## Estado

Primer lote de menciones indirectas completado con dos correcciones y cinco alertas conservadas (tres narrativas y dos de sistema). Pendiente certificación integral: examinar todas las relaciones anafóricas, sujetos tácitos, epítetos y paráfrasis sin depender de coincidencia lexical, revisar la totalidad de los eventos y grupos de campos contextualizados, y resolver las referencias culturales V78 aún inciertas. No hay denominador exhaustivo de menciones indirectas; no se asigna porcentaje semántico global. Validación gráfica, audiovisual, activación y ejecución quedan fuera de este lote.
