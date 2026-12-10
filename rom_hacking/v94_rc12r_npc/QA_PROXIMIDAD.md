# RC12R — Recuadro inferior de proximidad a NPC (diagnóstico)
Base de trabajo: rama RC12Q-B, commit 2c51ab11ae18cd5ac67adb3d3e6900f0d20c01c2. Alcance solicitado: recuadro inferior al acercarse al NPC, no diálogo TALK abierto al interactuar.

## Hallazgo
En ULJS00183 original se localizaron las tablas de nombre/oficio START_JP.LZS/char.dat (500 registros, stride 246) y CHAR.DAT externo (396, stride 258). Identidades cotejadas con el maestro V91-P02 (blob 95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45) y plan V93-S01 (SHA-256 348657adcc53e1124037d2f96c7d107bdb99bbebe0283071b448e137bd004f6d). Son fuentes candidatas de la ventana, no se ha trazado todavía la llamada del renderizador en ejecución.

Lote piloto: IDs internos 271–365, incluye aldeanos, servicios, familia, NPC de otras localizaciones y algunos objetos interactivos. 95 registros / 190 campos internos, 93 registros / 186 campos externos. El mapeo externo es i para 271–302, ausente para 303–304 (Tempei/Scribe), e i-2 para 305–365; se verifica por bytes japoneses exactos, no solo índice. No se extiende a todos los personajes o DLC. 23 bytes por campo, máximo 22 útiles más NUL; se preservan cabeceras, estadísticas, demás datos opacos y registros no seleccionados. Las 190 cadenas pasan la capacidad, 13 variantes compactas respecto al maestro (10 desbordamientos anteriores y 3 etiquetas Ranger uniformadas). No se modificó el maestro.
Ejemplos provisionales:
- Mabel / Guía dimensional
- Vene / Guía Mundo de Objetos
- Aldus / Vendedor de armas
- Solange / Vendedora de armaduras
- Nina / Comerciante general
- Tileyfa / Hospital demoníaco
- Emeraldia / Secretaria de Asamblea
- Papá / Padre de Adell
- Mamá / Invocadora
- Taro / Hermano menor de Adell
- Hanako / Hermana menor de Adell

## Prueba realizada
Ejecutada sobre ISO JP original SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. Roundtrip LZS y conservación de otros miembros START correctos. Hashes de tablas reconstruidas:
- interna: 13ac85023c62b011a712d0069e588596d001e7bfc5444fa2c632f9231d7886e5
- externa: 9f429b69dd31b65583a02dad6da5ab5ecc0ffa2e06ed149e588dcde8767ac428
- START diagnóstico: 1a0e7257bf41fd38f89be627eb9684c591db567b77e27f2f7719c069291337c2, 5012985 bytes.
- Capacidad original: 5012594 bytes; excede 391 bytes. El modo diagnóstico no escribe ISO. La ruta de integración acumulativa exige RC12Q-B exacta y bloquea desbordamiento. RC12Q-B tenía margen de 37613 bytes antes del cambio, pero no se ha medido la recompresión final sobre esa base.
- Informe JSON de 190 campos generado localmente, SHA-256 85f0a55517214191c940dfedf15083d2adf1d8ad584f7d5489b3f945cbb56c0b.
- Sin prueba PPSSPP en la ventana contextual ni ISO acumulativa nueva: no se disponía del archivo binario RC12Q-B reconstruido de la sesión anterior. No se declara corregida la ventana ni se aprueba versión.

## Reproducción
python rom_hacking/v94_rc12r_npc/apply_npc_labels.py original.iso QA_ORIGINAL.json
python rom_hacking/v94_rc12r_npc/apply_npc_labels.py RC12Q_B.iso QA_RC12R.json --output RC12R.iso

Para el cierre: recuperar RC12Q-B exacta, ejecutar integración, verificar anchura visual de nombre/oficio y demás elementos de la ventana, alternar NPC consecutivos, salir del alcance, interactuar, comprobar textos dinámicos, repetir en otras áreas y variantes DLC. Si la ventana obtiene nombres de otra fuente, trazar la llamada y restringir el parche a la fuente confirmada. No fusionar a rama canónica antes de aprobación. release_allowed=false.
