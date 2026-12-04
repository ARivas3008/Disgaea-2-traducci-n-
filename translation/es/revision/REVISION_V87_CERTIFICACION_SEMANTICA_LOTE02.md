# V87 — Certificación semántica contextual, lote 02

## Versiones y cobertura
Base narrativa V86 6643a9668df9b9a3f0b751085b2d3c05880724df; V87 5f33bcbc330377941fb60cd5409b10a269fb0569; JP 432745937bc609b6cb23f56b2adc2e2eda58ac2f. Sistema C V85 28777fc8581f7b946b98e8248fd24c65012749dd; C V87 a5740fe7fc4e1e9e1d319836fdb72b4a9f62d6d6. Mantener A1/A2/B V80.

Cotejo contextual acumulado: 112/1704 bloques (6,57 %, +65 desde V86), 734/6108 campos (12,02 %, +690 desde V86). Narrativa nueva: posiciones 32–90 y 605–607/620–622. Sistema: InProgramTxtDB 0–203, 425–443, 648–672, 285–291, 728–734, 777–783, 986–992; charhelp registros 86/87/100 (campos 0 y 1); recursos completos HABIT, THIEF, pirate, room, senator, darksun2 y judgment. Se trata de cobertura editorial, no garantía de ausencia de errores ni certificación visual. La cobertura individual se registra en V87_COBERTURA_CONTEXTUAL.tsv.

## Correcciones narrativas (7 líneas de cuerpo)
- 121, 0x2ED7A: precisión de la adyacencia entre atacante y enemigo.
- 2002041, 0xE455: aptitud de arma, no dominio ya adquirido.
- 108, 0x2D01D: 人間の姿のまま expresa apariencia humana; evita confundir identidad biológica con apariencia.
- 201, 0x2996B: se conserva el carácter interrogativo de la visión de Rozalin.
- 2002162, 0x168C0: 鬼のような expresa comparación, no especie literal.
- 205, 0x2B001: se adapta el rango militar del insulto de Tink como comandante; «mayor» también puede designar rango en español americano.
- 210, 0x2CF59: se explicita el antecedente del contraste entre la familia y el entusiasmo de Adell por combatir.

## Correcciones de sistema (5 campos)
base/InProgramTxtDB.dat: 74 bonificación por derrotar enemigos; 84 subida de nivel del objeto; 91 porcentaje de habitantes derrotados; 97 subida de nivel; 121 inicio de los ataques programados, sin sugerir ejecución simultánea, en concordancia con el tutorial 121. Sin modificaciones a columnas de identificación, JP ni estado.

## Cribado global
Los 7812 registros pasaron controles de estructura narrativa y/o comparación de textos, duplicados, números y formatos de sistema. No es una revisión semántica automática exhaustiva. 67 diferencias de representación numérica en sistema (números en palabras, ordinales, escalas y negaciones), 8 grupos de duplicados de sistema con variantes y un grupo narrativo con variación (puño/hacha de Toro). Se conservan las variantes justificadas por contexto. V87_CRIBADO_GLOBAL_ALERTAS.tsv registra los casos y decisiones; no sustituye la revisión contextual. Posible armonización futura: etiquetas Nijiranger/Prism Rangers en recursos diferentes; no se modifica sin cotejo de uso.

## QA tras lectura de main
12529 líneas y 1704 cabeceras idénticas; 1704/1704 claves narrativas JP–ES coincidentes (ID, recurso, registro, offset). 448 símbolos y formatos reconocidos en filtro ampliado (incluye ㍉), idéntica secuencia V86/V87. El número no es directamente comparable al filtro anterior de 407. C V87 conserva estructura y modifica exclusivamente cinco campos ES. 6108 filas de sistema, cero diferencias de secuencia printf JP–ES en el filtro aplicado. Sin prueba de ejecución, de concatenación real o reinserción binaria. No se altera JP, ISO ni EDAT.

## Próximo lote
Continuar en posición narrativa 91 y priorizar escenas de revelación, pronombres, variantes y grupos de campos concatenados. Sistema: continuar InProgramTxtDB 204 en adelante, saltando rangos cotejados, y revisar darksun1, dungeon, WISH, música, habilidades, objetos y fichas. Pendientes fuera de cobertura contextual: 1592 bloques y 5374 campos. Confirmación visual de Casera y atribuciones, PPSSPP y certificación binaria siguen abiertas.
