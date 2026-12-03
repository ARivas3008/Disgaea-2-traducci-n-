# V20 — Cierre de la revisión de atribuciones heredadas

Universo fijo: 3.977 intervenciones ETIQUETA_PREVIA de V12. Las 329 pendientes de V19 ya tienen ancla binaria y decisión documentada. Las 3.648 corroboraciones anteriores se conservan sin cambios.

| Método nuevo | Filas |
|---|---:|
| 05 ampliado, ID/rol/alias compatible | 78 |
| 08 ampliado, etiqueta gráfica explícita | 60 |
| 05 en revisión posterior DLC | 3 |
| Rol compartido en char.dat | 7 |
| Corrección propuesta Champloo | 8 |
| Retrato original + contexto contrastado | 173 |
| Total | 329 |

Resultado: 3.977/3.977 revisadas y ancladas (100 %); 3.804/3.977 (95,65 %) bajo criterio de corroboración V19 y nuevas asociaciones nominales/de rol o correcciones propuestas; 173/3.977 (4,35 %) con evidencia gráfico-contextual, sin vínculo nominal inequívoco en char.dat. Las 8 etiquetas históricas さかきばら se preservan; V20 propone チャンプル (Champloo), ID primario 310. No se modificó V12 ni el guion.

## Hallazgos
- 77 casos antes sin ancla: variantes de cabecera 07/05/08, modificadores 04/18, parámetros 06 y 0D independientemente opcionales, coexistencia 05 y 08. Se conservan los dos selectores cuando aparecen; 08 no FFFF se usa como etiqueta explícita.
- 66 casos repetidos alineados por secuencia dentro de la misma clave; 2 anclas múltiples delimitadas por anclas vecinas. 52 continuaciones de texto contrastadas dentro de una ventana de 400 bytes.
- 7 casos de selector 1160: rol 時空の渡し人 literal en +23 de char.dat (registros 278 y 317), retrato compartido, sin asignar nombre individual.
- 3 casos DLC: selector 350 cotejado con jp05 (2), selector 390 con jp17 (1).
- 173 casos gráfico-contextuales: Zenon 6040 (60), Usagi-san 6340 (31), Tink rojo 6200 (29), mujer enmascarada 6320 (29), hombre enmascarado 60 (14), Jennifer 6060 (6), Thursday 6070 (4). Los selectores 6040 y 6200 incluyen autoidentificación literal en otras intervenciones del mismo selector. El retrato 60 se comparte entre Shura y Serion; la etiqueta es un rol, no nombre individual.

## Integridad
Se comprobaron localmente las cabeceras, texto inicial CP932, límites y SHA256 de cada registro y archivo de las 329 filas. La huella FNV-1a64 agregada sobre ordinal, revisión, archivo, registro, evento, offset decimal, primera línea y etiqueta V12 es ccb3a4a8f1edd06c en lectura local y conector GitHub; FNV no es criptográfico. Blobs fuente: V12 6963f71f995f9180c6c5d6ab6672159a416ec49b, JP 432745937bc609b6cb23f56b2adc2e2eda58ac2f, V19 a0fad8d13834504bfba10973f51e2900b8584698.

[Tabla consolidada V20](ATRIBUCIONES_HEREDADAS_V20.tsv) contiene claves y estados, manteniendo columna histórica V19. Paquete local Disgaea2_V20_atribuciones_evidencias.zip, SHA256 e70b45c712416937ee1712ee6189f4875e2fbef7f60827542922a4e922588e3d, incluye 329 evidencias detalladas, tabla consolidada, continuaciones, código y validador para clon local. El validador de clon no fue ejecutado en esta sesión; se usó contraste de huellas entre entornos.

No se ejecutó PPSSPP ni se modificaron binarios. La revisión estática está cerrada; falta certificar dinámicamente las asociaciones y los casos especiales sin nombre nativo inequívoco. El indicador no abarca las otras 1.741 filas de V12 fuera de ETIQUETA_PREVIA.
