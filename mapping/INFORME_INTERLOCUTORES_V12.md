# V12 — Cierre del indicador textual de interlocutores

## Resultado
- Universo V10: 1.662 intervenciones inicialmente sin interlocutor establecido.
- Sustentadas V10: 1.357 (81,65 %).
- Nuevas resoluciones V11: 268.
- Nuevas resoluciones V12: 37 (24 jueces, 12 turnos de dos niños y 1 de Aktaren).
- Resultado: 1.662/1.662 = 100 % del criterio textual V10 (identidad, función, texto no dialogado o bloque mixto desglosado). Pendientes de esta cola: 0. Las 48 inferencias heredadas del DLC se revisaron textualmente aparte y no se añaden al denominador.

## Prueba nativa de los 37 últimos casos
La ISO japonesa suministrada se abrió y se extrajo SCRIPTPACK.DAT y START_JP.LZS. El flujo descomprimido de START_JP.LZS contiene una tabla de personajes; nombres CP932 en registros de 246 bytes, primer nombre en 0x8D3878, selector uint16 LE a +76. Se cotejó con los comandos 05 de los registros de talk17_jp.dat, talk20_jp.dat y talk00.dat. No se deduce el nombre por orden de mención.

| ID | Nombre nativo | Offset del nombre en flujo descomprimido | Intervenciones últimas |
|---:|---|---|---:|
|3025|ワルサスキー|0x8EF376|6|
|3026|ダダコ|0x8EF46C|6|
|2983|アクタレン|0x8EE50C|1|
|850|トロ|0x8F1518|12|
|860|クロ|0x8F160E|12|

Registros talk20_jp.dat 451, 453, 455 y 459: recuentos por cada ID 1, 2, 2, 1; total 6 por ID. talk17_jp.dat registro 22, offset 0x42D8: una aparición del comando 07 02 00 05 A7 0B. talk00.dat registros 1088–1099 y 1136–1147: 12 selectores 850 y 12 selectores 860 en cabeceras de diálogo. Detalle individual en revisión V12.

## Integridad editorial
Se conservan 5718 intervenciones y sus claves. 353 filas de V10 sustituidas por la decisión final V12, sin duplicar ninguna línea ni modificar texto original. Coincidencia exacta de las 14 columnas V10 en las 353 filas. Los otros 5365 registros se conservan sin cambios. La tabla consolidada V12 mantiene el esquema V10; la revisión V12 preserva la decisión original junto a la nueva. Los archivos V10 y V11 quedan disponibles como historial.

## Límites
100 % se refiere al indicador original, no a 100 % de nombres individuales ni a certificación binaria de todo el juego. Roles anónimos, narración, menús, efectos de sonido y voces colectivas se etiquetan como tales; no se inventan nombres. 3977 etiquetas heredadas y 31 etiquetas de pantalla inferidas fuera de este universo no se han revalidado íntegramente. Los 48 jueces DLC se corroboraron por texto y paralelos de la ISO base, sin auditar el binario DLC. No se ejecutó PPSSPP ni se modificó el guion JP/ES o la ISO; la tabla V12 es la capa de atribución para la siguiente integración. El rostro 6300 se desambiguó por el intercambio de cuerpos descrito en la escena (no se encontró como ID individual en la tabla). Para 500, el nombre nativo es ロザリー？, mientras que la identidad narrativa es el verdadero Zenon. Se preservan ambos niveles en la evidencia.

## Fuente
Ver hashes SHA256 y método de extracción en INFORME_INTERLOCUTORES_V11.md. Segmentación de los 29 bloques inicialmente mixtos en INTERLOCUTORES_SEGMENTOS_V11.tsv; dos casos mixtos adicionales identificados en V11 (8405 y 12813) documentados en V12.
