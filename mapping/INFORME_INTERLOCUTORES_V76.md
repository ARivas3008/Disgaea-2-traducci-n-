# V76 — Corroboración estática y exclusión de demos del universo narrativo

Se reabrió la ISO recuperable (692657506 bytes en esta sesión, ZIP truncado), START_JP y SCRIPTPACK. char.dat SHA-256 ddaac2d49c254c26d699ebcacdd7f2305884bb63a38de7b55918e125f5066bf9. Los 500 registros de nombre, rol y campos +4C/+4E coinciden con el catálogo V74. No se ejecutó el juego.

## Anclaje individual
Las 527 filas pendientes V21 se contrastaron con texto CP932 tras las cabeceras candidatas 05/08, delimitando modificadores 04/0E/18 (6 bytes), 06/0D (3), 08 (4) y primera cadena 01. Se comparó FNV-1a32 sobre puntos Unicode del texto inicial con el hash de la línea del guion JP de GitHub. 520 coincidencias únicas, 4 desambiguadas por segunda línea literal (1298,1302,2303,2307), 3 grupos de pausas delimitados (4823,3070,3072), 0 sin coincidencia. FNV no es criptográfico; el anclaje confirma texto y selector, no ejecución del opcode. El paquete local contiene offsets y SHA256 de bloque. El código se ejecutó interactivamente; el script autónomo empaquetado se compiló pero no se volvió a ejecutar de principio a fin.

## Universo narrativo
Los 16 demos tienen texto explícito デモ, número de evento/selector y mensaje antes o después de combate. Se clasifican como no aplicables al indicador narrativo, conservando las 1038 filas. 1022/1022 narrativas tienen algún respaldo (100 % sobre universo narrativo); el indicador histórico 1022/1038=98,46 % no cambia. Dos casos 3703 tienen respaldo limitado: se encontraron 26 anclas CP932 en los 13 archivos de capítulo, 2 variantes de evento 2002416 por archivo, sin nombre ni retrato demostrado. Excluyendo estos dos casos de evidencia limitada, 1020/1022=99,80 %.

## Propuestas de promoción bajo criterio estático nombre/rol V21
| Grupo | Filas |
|---|---:|
| V21 histórico | 511 |
| ID de unidad único + nombre/clase/rol compatible V74 + ancla textual | 287 |
| Gráfico compartido + nombre/rol y familia de contexto V10/V12/V74 + ancla | 76 |
| Rol explícito (Geo, adivino de objetos, reportero) | 23 |
| Nombre explícito en escena/familia (Eleanor, Gurosawa, Fubuki) | 22 |
| Autodenominación (Drago, Hilda, Jeda) | 3 |
| Total propuesta ampliada | 922 |
| Narrativas con respaldo aún pendiente de promoción | 100 |
| Demos no aplicables | 16 |

411 nuevas propuestas de corroboración estática: 922/1038=88,82 % sobre universo original, 922/1022=90,22 % sobre universo narrativo. No se redefine ni sustituye silenciosamente el indicador histórico V21 de 511/1038. La promoción es una decisión de auditoría V76, no una prueba de selección efectiva ni garantía de nombre propio para roles genéricos. Los retratos compartidos requieren contexto; la coincidencia del campo gráfico sola no autoriza promover. Se mantienen 100 casos con respaldo pero sin promoción, incluidas escenas de Zenon, Pleinair, Papá y roles restantes. La tabla V76_CORROBORACION_1038.tsv contiene el estado por fila, hash de primera línea, justificación y decisión; no se modifican tablas anteriores.

No se alteró ISO, DLC ni guion. No se hicieron pruebas PPSSPP. Siguiente: demostrar las 100 atribuciones residuales con evidencia contextual independiente o selección en ejecución, y documentar los demos como casos técnicos, no personajes.
