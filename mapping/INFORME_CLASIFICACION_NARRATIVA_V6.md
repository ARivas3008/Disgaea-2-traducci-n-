# Revisión narrativa V6
Fecha: 2026-12-02. Continúa la clasificación V5 sin modificar los guiones.

## Resultado
| Indicador | V5 | V6 |
|---|---:|---:|
| Registros EXTRA inventariados | 1092 | 1092 |
| Certeza temática alta | 874 | 1049 |
| Certeza temática media | 217 | 43 |
| Sin categoría | 1 | 0 |

Se revisaron los 217 registros de certeza media y el único de certeza baja (218 filas). Se promovieron 175 a certeza alta (174 de media y 1 de baja). Los otros 43 conservan explícitamente la incertidumbre. La certeza es temática, no una certificación de capítulo, interlocutor o ejecución. La revisión combina lectura de fragmentos japoneses, secuencias de eventos, variantes, etiquetas faciales y cotejo textual selectivo; no constituye una revisión filológica integral.

## Correspondencias comprobadas con la transcripción suministrada
- 1216, talk12_jp.dat, registro 950, 0x2DB80: CM1230, epílogo del episodio 12. El JP presenta rostro 6330 y dos pausas consecutivas. La referencia inglesa `disgaea 2 game script.txt`, líneas 8986–9001, identifica a Pleinair sola en el noticiero y contiene dos intervenciones silenciosas. La coincidencia textual y narrativa es suficiente para la asignación editorial; no se ha comprobado el comando binario ni la activación.
- 1409 y 1410, talk00.dat, registros 1596 y 1598: CMMID, final alternativo de Vyers antes y después del combate. Referencia inglesa, líneas 9986–10036: deseo de ver el final, insulto de jefe intermedio, derrota y comienzo de la música.
- Las demás referencias de la tabla siguen siendo candidatas, incluso las fases de aldeanos inferidas mediante sufijo módulo 20.

## Pendientes de certeza temática (43)
| Grupo | Registros |
|---|---:|
| NPC genéricos de la familia 4500, asociados al Mundo de los Objetos | 26 |
| NPC de clases y variantes del torneo, ubicación exacta pendiente | 10 |
| Saludos de hospital asociados por contexto | 2 |
| Recompensa de herrero asociada por rostro y contexto | 2 |
| Interacción con Geosímbolo | 1 |
| Respuesta genérica de Prinny próxima a asambleas | 1 |
| Interacción con barco | 1 |

No es correcto promover estos registros únicamente por proximidad numérica. Requieren prueba adicional de ubicación, función o condiciones de aparición.

## Integridad y archivos
- 1092 claves únicas; cero cambios en claves, líneas de origen, offsets, orden y encabezados JP/ES.
- 218 filas de revisión, una por registro priorizado.
- Guion JP y ES permanecen intactos; el archivo V6 es una capa de clasificación.
- [Mapa V6](DISGAEA2_EXTRA_clasificacion_narrativa_V6.tsv) (blob 31282784c568a9db982c06d11ccbf85267510a52).
- [Registro individual](REVISION_NARRATIVA_V6.tsv) (blob 361ce1599fa6e6abdb27f1296482aed279072862).

## Siguiente fase
V7: resolver los 43 casos restantes con fuentes adicionales, precisar hablantes y capítulos, verificar correspondencias candidatas y variantes. Las 36 demos de prueba y la activación binaria siguen pendientes. No se ejecutó PPSSPP.
