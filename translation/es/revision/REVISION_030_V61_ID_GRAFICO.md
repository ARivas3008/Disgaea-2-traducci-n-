# V61 — Auditoría de excepciones del ID gráfico 254

Se releyeron los 500 registros de START_JP.LZS/char.dat y los 1596 bloques ANM de los tres archivos comunes y 565 entradas de ANMPACK, SHORTANIMEPACK y CUTINPACK. Coincidencia exacta del índice de bloques con V60. Campo 0x4E: 100 códigos distintos, 99 tienen bloque ANM; 254 no. 489/500 registros coinciden (97,8%). No se cambia el denominador para declarar 100%.

Se examinó también CHAR.DAT exterior: 396 registros, stride 258, SHA256 6335e301d60e13ee56b1e45bdee065bd4358772d22926323e5319be0d04e0a9d. Diez excepciones tienen el mismo ID de personaje y código 254 a 0x52 y el mismo valor auxiliar a 0x58. La segunda puerta (registro 485, ID 3059) no figura en esa tabla. Cañón oscuro (261), Gargantúa (396) y nave pirata (397) comparten todos los campos binarios fuera de nombre/clase e ID de personaje; puerta (300), interruptor (302) y puerta (485) también.

| Registro | ID char | Campo 0x4E | Campo 0x54 | Observación |
|---:|---:|---:|---:|---|
|261|2300|254|254|Cañón oscuro|
|262|2301|254|254|Cañón secundario|
|263|2302|254|254|Cañón principal|
|264|2600|254|254|Sol oscuro|
|265|2601|254|254|Sol oscuro|
|266|2602|254|254|Sol oscuro|
|300|2929|254|2210|Puerta|
|302|2931|254|2210|Interruptor|
|396|4001|254|254|Gargantúa|
|397|4010|254|254|Nave pirata|
|485|3059|254|2210|Puerta|

2210 coincide con START_VM_JP/anm0002.dat bloque 27, offset descomprimido 1961184, 103136 bytes y 43 acciones. ID char 4010 coincide numéricamente con START_VM2_JP/anm0001.dat bloque 57, offset 721952, 8848 bytes y 13 acciones. Ninguna coincidencia alternativa demuestra selección gráfica por el motor. Siete excepciones sin coincidencia alternativa en esos dos campos. Todos mantienen 254.

MAPPACK: 287 entradas, 253 LZS descomprimidos, 969 subarchivos indexados preservando duplicados por índice, 34 datpsp directos. Dos bancos MDR comunes con tablas de 99 y 8 entradas de cuatro LE32; semántica pendiente. No hay fila 254 en primera columna de las tablas de acciones humana y monstruo. DIS2_PSP_DATA (262144000 bytes) íntegramente cero.

Entregable local Disgaea2_V61_auditoria_ID_grafico.zip (500 registros QA, 11 excepciones, 969 subarchivos de mapas, 107 entradas MDR, QA JSON, README). Integridad ZIP comprobada. No contiene binarios del juego.

No se ejecutaron trazas PPSSPP ni se modificó la ISO. Pendiente: identificar cargador que interpreta 254, recursos específicos de escenario y confirmar los 11 casos en ejecución. El diagnóstico cubre 500/500; la coincidencia directa sigue siendo 489/500.