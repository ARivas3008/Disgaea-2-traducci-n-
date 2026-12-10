# RC12P — matriz de certificación integral
Base fijada: `532dd43a63924a2534fa4f93f6a024acba9c3734`.
ISO objetivo: 862767104 bytes, SHA-256 `6b2d7f548e167065ec56587ed8beca5ecf3754f9396900008893a052e31d7160`.
PPSSPP 1.20.4. Cualquier otra ISO es una fixture, no una prueba de aceptación de RC12P.
## Estados
PASS_RUNTIME (ejecutado con evidencia); PASS_STATIC (solo bytes/estructura); FAIL; BLOCKED; NOT_RUN. No convertir PASS_STATIC en PASS_RUNTIME. No cambiar el maestro ni integrar correcciones sin aprobación.
## Cobertura requerida
| ID | Caso | Criterio de aceptación |
|---|---|---|
| BOOT-01 | Arranque en frío con perfil limpio | Sin saltos de audio, cheats, hooks externos ni IgnoreBadMemAccess; título y nueva partida |
| BOOT-02 | Reinicio, guardar/cargar | Partida nativa persistente, después de cerrar emulador; no confundir savestate |
| NAR-00 | Prólogo y ritual 101 | Texto maestro, rótulos, retratos, paginación, fuente v/z y dos puntos |
| NAR-01..13 | 13 episodios de Adell | Todas las escenas previas/posteriores de cada batalla, NPC por capítulo y epílogos; carátulas en contexto; registrar IDs |
| AX-01 | Modo Axel | Todos los episodios y variaciones; conservar traducción y gráficos |
| END-01 | Final normal y créditos | Continuidad del final y FIN; conservar créditos acordados |
| END-02 | Finales alternativos | Axel, Etna, Laharl, malo, peor, Tink, Mid-Boss y demás ramas nativas que se identifiquen |
| POST-01 | Eventos especiales y postgame | Asamblea, personajes secretos, Dark World, Land of Carnage, piratas, jefes opcionales, ciclo nuevo |
| UI-01 | Menú principal, opciones, pausa | Todos los estados y valores, navegación, confirmación/cancelación, textos japoneses pendientes |
| UI-02 | Pueblo y sistemas | Tiendas, hospital, almacén, equipo, estadísticas, creación, reincarnación, nombres largos, habilidades, tutoriales |
| BAT-01 | Combate | Ataques, cadenas, lanzamiento, geosímbolos, derrota/victoria, movimientos, magia y efectos, vuelta al pueblo |
| BAT-02 | Item World y tribunal | Pisos, salidas, tiendas aleatorias, condenas y desbloqueo de historia |
| VIS-01 | 22 IDs de interlocutor | Cada ID en su escena real, las posiciones efectivamente usadas, contraste, línea base, retrato y cuadro, incluidos Papá y Axel |
| VIS-02 | Texto y fuente | 1584 claves base + 120 DLC, sin palabras perdidas, controles conservados, sin recortes, espacios finales o saltos prematuros |
| VIS-03 | 17 carátulas, prólogo y FIN | Cada recurso visible en su escena real; contabilizar por separado el hash de textura |
| DLC-01 | 18 EDAT/5 variantes | Verificación SHA-256 y selección/activación real; casos con y sin DLC, diálogos y guardado/carga |
| AUD-01 | Audio | Voces, BGM, efectos, vídeo; comparación con JP y transiciones, sin audio desactivado ni dispositivo dummy para evaluación acústica |
| MEM-01 | Estabilidad | Registro continuo por escena, ciclos de guardado/carga y sesiones prolongadas; cero errores críticos atribuibles |
| DIST-01 | Instalador | Windows GUI autónoma, selección nativa, ISO válida/inválida, DLC opcional, hashes de salida |
## Registro
Por caso: ISO SHA, versión emulador, configuración, partida y escena/ID, pasos, resultado observado, captura/log y su hash, severidad si falla. Las ramas alternativas y escenas aleatorias requieren partidas japonesas compatibles o recorridos reales. Mantener los originales comerciales privados.
