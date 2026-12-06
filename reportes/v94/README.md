# V94-RC03 — Reporte de betatesting y recuperación (2026-12-05)
Estado: **bloqueado para ejecución nueva; no candidato distribuible**. Base: commit 17cd408cb57bea01e12a08d0236566e56bef6070. V90-P09 intacto. Rama de implementación: v94-rc03-native-recovery.

## Incidencias
| ID | Severidad | Versión / recurso | Problema y posible causa | Evidencia / reproducción | Solución / estado |
|---|---|---|---|---|---|
| QA-001 | Crítica | RC01, SCRIPTPACK.DAT | Now Loading; 99 Bad memory access; variante narrativa+gráficos falla en Atrac3. Causa probable: cambios de distribución interna; causa exacta no demostrada. | QA_V94_RC02_RUNTIME.json: original 0, RC01 99, RC02 0 hasta prólogo. | RC02 conserva 3.362.798 bytes y offsets de miembros, 426 registros físicos; regresión histórica inicial resuelta parcialmente, aliases aún sin cobertura. |
| QA-002 | Crítica | RC03, EBOOT / 0x088A9D1C | Hook funcional solo en RAM; EBOOT cifrado y BOOT.BIN cero según informe histórico. No se ha certificado cave persistente ni carga/relocaciones. | QA_PROPORTIONAL_RUNTIME.json; inspección de bytes del hook. | Herramienta prepare_native_elf.py, commit 8cbf6bdb5e1caccb32d0033fb38ef9f7a59d6e04; exige ELF, hash, PT_LOAD ejecutable, revisión de cave y bytes originales. No ejecutada sobre EBOOT. Abierta. |
| QA-003 | Grave | RC03, primer commit del diagnóstico | J histórico 0404220a apunta a 0x08881010, no 0x08801000. | Comparar ba8e363ef8022e575d08d04ab06792e926a3b4bd con 17cd408cb57bea01e12a08d0236566e56bef6070; decodificación MIPS estática. | Ya corregido en último commit RC03 (0004200a). Verificación estática nueva: salto y retorno correctos. No nueva prueba en PPSSPP. |
| QA-004 | Grave | P04 / RC03, FontB | Fórmula anterior 14 - alto FTD y ancho 272 provisional, mientras hook RC03 usa 15 - alto FTD; ASCII distinto y ancho real del cuadro sin certificar. | apply_layout.py y QA_PROPORTIONAL_RUNTIME.json; iiii 20 px, mmmm 32 px históricos. | audit_proportional_event101.py, commit 6d5a3f5d6847a3f6d2b8dd154c64ff68ca9e3ca7: importa P04, usa métrica RC03, rechaza glifos no mapeados, exige dimensiones. Pendiente ejecución real. |
| QA-005 | Crítica | RC03, TALK01, registro 920, evento 101 | El ritual completo en dos bytes no cabe con los aliases históricos. Paginación sola no recupera espacio suficiente. | 35 grupos, 22 turnos, 2328 caracteres ES; 2082 bytes de grupos JP, registro 2774. Límite inferior nuevo 5418 bytes (sin páginas adicionales). Crecimiento mínimo 2644; ahorro histórico 619; déficit mínimo 2025. | No sobrescribir. Estudiar almacenamiento adicional seguro o codificación mixta con soporte nativo. Abierta. |
| QA-006 | Grave | RC03, FontB | 90 aliases ASCII no equivalen a todos los 95 caracteres ASCII imprimibles; ':' tiene antecedente de índice 0 en P05. | QA_EVENT101.json y probe_doublebyte.py. | Auditoría exige glifo y métrica válidos; no se ha probado cada símbolo. Abierta. |
| QA-007 | Grave | RC03, ritual | Control 0B no certificado en offset 1887. No insertar continuación antes de él. | EVENT101_PLAN.json, QA_EVENT101.json. | Herramienta rechaza páginas extra ante control no certificado. Abierta. |
| QA-008 | Crítica para QA | Entorno actual | Python y contenedor no se iniciaron (ClientError), por ello no se pudo abrir ISO/AppImage, tomar capturas, compilar ni iniciar PPSSPP. | Intentos de ejecución fallidos en este turno; no son fallos del juego. | Sin nueva evidencia visual ni instalador. Pendiente. |

## Evidencia histórica y nueva
- [QA RC02](../../releases/QA_V94_RC02_RUNTIME.json).
- [QA dos bytes / círculo](../../rom_hacking/v94_rc03/QA_RENDER_PAGINATION.json): tres grupos, cuatro páginas, sin accesos inválidos, con retrato e interlocutor conservados en continuación.
- [QA proporcional](../../rom_hacking/v94_rc03/QA_PROPORTIONAL_RUNTIME.json): 'La Pucelle' tinta 140→70 px; avance 73 px; máscara japonesa igual en una comparación; capturas referenciadas por SHA-256.
- Nueva verificación estática del hook mediante intérprete JS de un subconjunto MIPS, con delay slots: 14.336 combinaciones / 14.336 correctas (7 leads, 4 trails, 256 valores de alto FTD, puntero nulo/no nulo). No equivale a PPSSPP.
- [Imagen de auditoría estática](evidencia_estatica.svg) — diagrama generado de cifras y direcciones verificadas; **no captura de juego**.
- Los PNG históricos proportional_before.png, proportional_after.png y probe_fixed27_mama_page1.png no se encontraron en los directorios RC03 consultados; los hashes y nombres sí están registrados. No se fabricaron capturas.

## Cobertura acumulativa: evidencias históricas, no certificación nueva
| Componente | Total | Integrados | Probados | Correctos | Errores | Pendientes | Porcentaje de ejecución certificada integral |
|---|---:|---:|---:|---:|---:|---:|---:|
| Narrativa base (bloques únicos) |1584|ND|ND|ND|ND|1584 sin certificación completa|ND|
| Narrativa DLC (bloques únicos) |120|ND|0 documentados aquí|0|ND|120|0% documentado|
| Inventario narrativo total |1704|ND|ND|ND|ND|1704 sin certificación completa|ND|
| Ritual RC03 (grupos nativos) |35|3 en probe aislado|3 históricos|3 en prueba acotada|ND|32 no probados|8,57% prueba acotada; no integral|
| Registros físicos RC02 |426|426 históricos|ND|ND|ND|426 sin validación individual|ND|
| Sistema |6108|3807 en S02 aislado|ND|ND|ND|6108 sin certificación individual|ND|
| FontB glifos españoles |42|42 históricos|ND|ND|ND|42 sin validación individual|ND|
| Carátulas |17|ND|ND|ND|ND|17 sin certificación|ND|
| Etiquetas personajes |21|ND|ND|ND|ND|21 sin certificación|ND|
| Vídeos PMF |9|ND|ND|ND|ND|9 sin certificación|ND|
| EDAT |18|18 reconstruidos S02 estáticamente|0 documentados aquí|0|ND|18|0% documentado|
| Variantes DLC |5|5 reconstruidas estáticamente|0 documentados aquí|0|ND|5|0% documentado|

ND = no determinado; no sustituir registros físicos por bloques editoriales. Pruebas nuevas PPSSPP: 0. Capturas nuevas: 0. No publicar EXE mientras falten pruebas limpias y Windows. No modificar créditos ni gráficos de Axel.

## Reproducción estática
Desde raíz del repositorio: `node reportes/v94/check_hook.cjs`. La lógica equivalente se ejecutó en este turno sobre los bytes recuperados; el CLI Node publicado no se ejecutó localmente por ClientError. La prueba no certifica registros vivos, relocaciones, loader ni el render completo.

## Partidas externas
Se localizó un índice japonés con sección de partidas de 魔界戦記ディスガイア2 PORTABLE: https://www.save-editor.com/bbs/savedata/psp/bbs.cgi . No se descargó ni verificó un save ULJS00183 compatible; ningún archivo se contabiliza como evidencia. El archivo del proyecto ULUS10461.7z tiene identificador nominal de región distinta; no usarlo sin comprobación del contenido y conversión explícitamente validada.
