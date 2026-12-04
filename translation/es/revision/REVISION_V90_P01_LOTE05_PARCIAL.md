# V90-P01 — revisión contextual parcial

Base: V89, main f0c7048e0e60b1eff27bdcb5edeb68fcd3993b99. Esta entrega parcial no sustituye la certificación de V90 completa ni alcanza el mínimo de 20 pp.

## Cobertura efectiva
- Narrativa: 799/1704 (46,89 %), +5 bloques: posiciones 94, 96, 98, 107, 108. Cotejo directo de los textos JP y ES, capítulo 3: NPC y dos escenas de historia.
- Sistema: 3444/6108 (56,39 %), +84 campos de magic.dat, registros 255–296 inclusive (nombre y descripción), parte B. Cotejo JP/ES de cada campo.
- Global: 4243/7812 (54,31 %).
- Cambios: 5 líneas en 2 bloques narrativos y 6 campos de sistema. Los otros bloques y campos examinados se conservan.

## QA y límites
Las 1704 cabeceras de evento ES permanecen idénticas; el JP contiene 1704 cabeceras. Cobertura: 89 claves antes pendientes, sin duplicar; sistema B conserva todas las columnas no editoriales y los símbolos de control reconocidos en las seis cadenas modificadas. No se modifican JP, offsets ni binarios. No se comprueba ejecución, anchura ni reinserción en PPSSPP. Los estados PROVISIONAL_SISTEMA se conservan. Se mantienen A1 V88, A2 V89 y C V87. Los archivos P01 son candidatos de revisión, no una versión jugable ni un cierre de V90.

## Pendiente de V90
Para llegar al mínimo del lote faltan 336 bloques y 1138 campos adicionales respecto de esta entrega parcial (objetivo de +341 y +1222 desde V89). Priorizar las escenas largas y el resto de magic.dat, mitem.dat y demás recursos B.
