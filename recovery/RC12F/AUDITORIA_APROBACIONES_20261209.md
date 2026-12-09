# RC12F — auditoría de decisiones y recuperación (2026-12-09)

## Resultado de esta sesión: original auténtico recuperado

Se leyó íntegramente el ZIP japonés aportado en el proyecto, no una reconstrucción rellenada:
- ZIP: 404886690 bytes; directorio central legible; una ISO de 854360064 bytes (404886462 bytes comprimidos).
- SHA-256 de toda la ISO: `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`, idéntico a QA_BETA.json y RC11O.
- Lectura independiente de los 20 rangos originales de chapter_overlay.json: 20/20 SHA-256 coincidentes. Se verificó el origen de cada rango, no el XOR de destino ni la ejecución.
- Rango del prólogo: 610682240, 131072 bytes, SHA-256 `4d5f2a5d10fd12b0421be45dafd790498882f602e008f06df3eb00d016c26dad`. El destino aprobado RC12F sigue fijado en approved_prologue.json.
- Rango FIN: 591402480, 8192 bytes, SHA-256 `2f9298e048eaaa77930ef2c3ec7cc032bb6ebbfb2abe6b760ece7ff1f2b2b7d6`.
- Otros rangos coincidentes: name.txp y bg110,120,130,140,150,160,170,180,190,200,210,220,230,810,820,830,840.txp.
- No se modificó ni publicó la ISO. El bloqueo histórico de ZIP truncado queda superado para la copia disponible en esta sesión; no se modifica retroactivamente la QA histórica.

## Decisiones que deben conservarse

| Elemento | Clasificación | Evidencia |
|---|---|---|
| Maestro JP→ES V90-P09, 1584 base + 120 DLC + 6108 entradas de sistema | Referencia editorial definitiva; no aprobación individual de toda cadena ni reinserción | AGENTS.md; BASE_CANONICA.md; instrucciones del usuario del 05/12 |
| V92-P04 | Reutilización solicitada explícitamente: «acá ya está la lógica, tomala y usala» | conversación 04/12 |
| FontB RC04 y renderer proporcional persistente, sin reducir tamaño | Aprobación visual del perfil RC05 Beta 02; conservar | AGENTS.md, 06/12 |
| Distribución por píxeles y bytes, palabras completas, hasta tres filas, sin espacios finales | Invariante aprobada; 340 px/101 bytes/paso 112 es perfil de prueba, no límite universal | AGENTS.md |
| Raya inicial de Adell RC06 (evento 101) | Corrección específica aprobada; no borrar guiones legítimos | AGENTS.md; rom_hacking/v94_rc06/EDITORIAL_OVERRIDE.json |
| Terminología gráfica de Axel | Decisión expresa de conservarla como estaba | AGENTS.md; conversación 05/12 |
| Créditos finales | Decisión expresa de dejarlos como estaban | AGENTS.md; conversación 05/12 |
| 17 carátulas (13 Adell, 4 Axel) y FIN compartido | Integración solicitada; deltas conservados; no consta aprobación visual individual de las 17 ni prueba de todos los cierres | RC11U README, 08–09/12 |
| Prólogo y z de «vez» RC12F | Aprobación registrada, delta exacto protegido; no reemplazar por RC12E o anteriores | rom_hacking/v94_rc12f_prologue/README.md; approved_prologue.json |
| v/z de FontB y dos puntos RC11S/T | Correcciones solicitadas y código preservado; RC11S visual inconclusa, falta delta final y verificación de diálogos reales | RC11S QA_NATIVE y QA_PPSSPP_VISUAL_01; normalize_vz_colon.py |
| Etiquetas de interlocutores | Edición solicitada, name.txp provisional; no aprobada definitivamente | RC12F README; AGENTS.md |
| GUI de RC11T, diseño visual acordado, EXE x64 autónomo | Requisito obligatorio; usuario rechazó un diseño previo distinto del acordado; conservar flujo y apariencia, no sustituir por actualizador incremental | AGENTS.md; conversaciones 08–09/12 |
| ISO japonesa, 18 DLC opcionales, una ejecución, salida nueva, hashes y versiones recuperables | Requisitos permanentes de entrega | AGENTS.md; conversación 09/12 |

La lista inicial no era exhaustiva: faltaban decisiones de conservación (Axel, créditos), corrección editorial RC06, condiciones exactas de paginación y de distribución. Una orden de continuar o alcanzar el 100% no equivale a aprobar todos los cambios concretos ni autorizar una release. No se recuperaron todas las conversaciones originales; no se afirma exhaustividad de aprobaciones.

## Avances históricos que deben recuperarse sin atribuir aprobación nueva

- RC11O: 1584/1584 claves narrativas base instaladas históricamente; SHA-256 de ISO objetivo `0ae0306931827e5a602e6a0f96af42b8ff90163bee20363491c504fa9df400e6`; no certificación global de ejecución.
- RC11R: 120/120 claves DLC, 18 EDAT/5 variantes; merge_dlc.py integra 530 registros base compartidos por variante sin pisar las 120 claves. El objetivo de los cinco deltas del EXE histórico se fija en QA_BETA.json, no en los EDAT previos al merge.
- V93-S01/S02: 3807 candidatos de sistema, 42 glifos; prueba histórica de título y configuración; recortes/solapamientos pendientes. No confundir con las 6108 entradas editoriales ni asumir que todos los menús están en RC11O.
- Visual01–04, DLC visual01, ANM03–08, mapas (287) y PMF (9): herramientas, catálogos, deltas parciales y auditorías preservados. La presencia de los informes no demuestra que todos sus binarios estén presentes o integrados en el EXE. Consultar translation/es/graphics/README.md y tools/recovery/README.md.
- RC11S/T: correcciones de fuente sobre START y cinco variantes EDAT; conservar las huellas históricas, no usar automáticamente RC11S como sustituto de RC11T.
- RC12F: capa de 20 rangos gráficos (17 carátulas, FIN, prólogo aprobado, nombres provisionales); el prólogo nuevo sustituye el registro anterior, no se suma a él.

## Comparación de historia Git

Comparación GitHub con la base canónica: V91-P02, V92-P06, cuatro ramas paralelas V92, V93-S02, V93-unificacion, RC11U y RC12F aprobado son ancestros (0 commits exclusivos). Esto acredita ascendencia, no equivalencia de los archivos actuales. v94-canonical-integration diverge por un commit exclusivo: .github/workflows/canonical-integration-source.yml (flujo de empaquetado de fuentes, no cambio aprobado de juego). No se fusionó automáticamente. SOURCE_LOCK.json inventaría 829 archivos heredados, no 829 archivos de datos ejecutables completos.

## Reconstrucción: estado y orden

1. ISO original: comprobación completa PASS en esta sesión.
2. RC11T: se localizó de nuevo el registro histórico de Library (12835840 bytes), pero su materialización de bytes fue denegada. RC11S también denegado. No se dispone de estos ejecutables para extraer sus assets.
3. Reproducción desde fuentes: verificar ELF descifrado y 18 EDAT japoneses + PARAM.PBP, ejecutar los checkpoints RC10H/RC11A–G/RC11O (rebuild_all.py, collect_payloads.py, beta/recover_base.py), cotejar las huellas de cada etapa. No se ejecutaron estos pasos en esta sesión: no se logró montar el árbol GitHub en el entorno local y no se comprobó la disponibilidad actual de los DLC JP ni ELF.
4. Regenerar los cinco deltas base/DLC tras rebuild_all_dlc.py y merge_dlc.py; base.d2p.gz mediante make_delta.py desde original y RC11O exactos. Verificar los seis hashes históricos en QA_BETA.json.
5. Recuperar las correcciones de fuente con fix_vz.py y normalize_vz_colon.py (base y DLC), generar font_base y cinco font_dlc, comprobar hashes, límites y métricas. Recuperar background.png auténtico y manifest.json real.
6. Auditar coexistencia de sistema y gráficos históricos; mantener decisiones anteriores. Integrar chapter_overlay.json y approved_prologue.json una sola vez.
7. Compilar el EXE x64 GUI autónomo, probar Windows y PPSSPP con la ISO completa y con/sin DLC; publicar versión reproducible y sus hashes. No liberar antes de completar esas comprobaciones.

Estado: **preflight original y rangos de origen verificados; deltas narrativos/fuente y compilación todavía pendientes.** No se inventó un manifiesto, no se marcó ninguna nueva aprobación ni se alteró una rama histórica. `release_allowed=false`.
