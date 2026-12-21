# V91-P03 — Game Script maestro

Consolidación determinista del inventario V91-P02 más las 79 correcciones
editoriales de A09L y tres correcciones terminológicas en sistema.
Se mantienen 1.704 registros narrativos (1.584 base + 120 DLC) y 6.108
de sistema (5.973 base + 135 DLC): 7.812 registros en total.
El japonés original, las claves, controles y orden de registros no cambian.

- [Español](GAME_SCRIPT_ES_MASTER.txt)
- [Japonés](GAME_SCRIPT_JP_MASTER.txt)
- [JSON bilingüe](GAME_SCRIPT_MASTER.json)
- [Auditoría](QA_MASTER.json)

## Terminología vinculante

ウサギ / うさぎ: Conejo. ウサギさん: Señor Conejo en diálogo; cuando
el rótulo original no contiene honorífico, Conejo.
サメ: Tiburón; サメさん: Señor Tiburón. No trasladar Usagi, Sammy
ni Shark de la edición inglesa. Pleinair y Axel se mantienen.
El nombre distinto サメド (Samed) no se sustituye por coincidencia parcial.
Los tres registros de sistema base antes inconsistentes son
magic.dat 223 campo 0 y mitem.dat 492 campos 0/1.
Las 79 correcciones A09L se reaplican exactamente desde su archivo
editorial de overrides, sin reinterpretación.

## Reproducción

Desde la raíz: `node script/master/build_master.mjs . script/master`.
Las seis fuentes están fijadas por blob SHA-1. Source_commit identifica
el punto histórico de partida; las nuevas fuentes V91-P03 fijadas
por hash incorporan los cambios posteriores. Las vistas se regeneran
con el JSON; no se editan de forma independiente.

Verificar los artefactos acumulativos con el guard de
`rom_hacking/qa/a09p`. El máster es inventario editorial recuperado;
no certifica todos los recursos gráficos ni la ejecución en PPSSPP.
