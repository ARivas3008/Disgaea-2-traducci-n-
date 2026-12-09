# Base canónica acumulativa RC12F — recuperación

Punto de partida obligatorio para futuras integraciones aprobadas. Esta rama conserva íntegramente el árbol de desarrollo RC12F (commit df1f1f00a5efa676575e988f4b34371be26559fe, 829 archivos) y el único ejecutable disponible aportado por el usuario. No es una compilación integral lista para distribución. No se sobrescriben ramas históricas.

## Inventario de continuidad
| Componente | Referencia y estado |
|---|---|
| Maestro editorial JP→ES V90-P09 | `script/master/GAME_SCRIPT_MASTER.json`: 1584 bloques narrativos base + 120 DLC, 6108 entradas de sistema; mantener el maestro, no afirmar que todas las entradas provisionales están aprobadas. |
| Renderizador proporcional, FontB y paginación aprobada | AGENTS.md, rom_hacking/v94_rc05 y rc06, fuentes canónicas RC07–RC11O. Mantener la corrección de Adell y no volver al límite de 27 caracteres. |
| Narrativa base | rom_hacking/v94_rc11o/QA_CUMULATIVE_RUNTIME.json: 1584/1584 integrados históricamente en la candidata local; reproducir sus hashes de recursos, no confundir esa auditoría histórica con una ISO actual. |
| DLC | rom_hacking/v94_rc11r_dlc/QA_NATIVE.json y rebuild_all_dlc.py: 18 archivos, cinco variantes, implementación histórica; opcionales en el parcheador. |
| Corrección v/z y dos puntos | rom_hacking/v94_rc11s_font y v94_rc11t_font; conservar fuentes y pruebas. La primera prueba RC11S fue inconclusa; el informe histórico aportado posteriormente describe v y z verificadas en diálogos diagnósticos RC11T con inicialización de audio omitida. Conservar la normalización RC11T a 7×9 px y los dos puntos desplazados 2 px; captura de estos últimos pendiente. Deltas finales no disponibles. Véase la adenda de la [auditoría](AUDITORIA_APROBACIONES_20261209.md). |
| 17 carátulas y FIN | patcher/windows/assets/chapter_overlay.json; 18 rangos de capítulos, un recurso de cierre compartido. No afirmar que todos los cierres individuales están verificados. |
| Nombres | name.txp: rango adicional provisional, no aprobación gráfica definitiva. |
| Prólogo | patcher/windows/assets/approved_prologue.json: corrección RC12F del usuario; reemplaza solamente el rango histórico anm7101.dat/block1/plane0. SHA256 de plano destino b42fcd5829a0f24c9e4143a22cf490d41a1ad746fd3b7cf73eeeff128d086d36. |
| Interfaz y motor | patcher/windows: GUI original RC11T, ISO JP y DLC opcionales, nueva capa RC12F. No compilado integralmente. |

## Ejecutable recuperado
[Disgaea2_Actualizador_Grafico_RC12F.exe](Disgaea2_Actualizador_Grafico_RC12F.exe) — copia exacta del archivo aportado por el usuario, 2375168 bytes, SHA256 c2838c3f0dfbee9aef4fff5e6831c036937a45d3501691d8e2f36076054863c3, Git blob 848f4ea1281d5e58ebae04e6a5d1cb49d4c3d872. Solo se guarda como referencia histórica: no contiene los deltas de texto base ni DLC y no se entrega como sustituto del acumulativo. Las fuentes y los 20 rangos están en patcher/rc12f_graphics_updater. La revisión de este archivo no acredita ejecución en Windows ni PPSSPP.

## Recuperación y bloqueo de publicación
SOURCE_LOCK.json fija todos los blobs heredados, sus tamaños y el ejecutable de referencia. Faltan manifest.json, base.d2p.gz, cinco deltas DLC, deltas de fuente base/DLC y background.png. El usuario informó que no dispone de otro ejecutable: no repetir la petición de RC11T como si estuviera disponible. Continuar por reconstrucción desde originales y fuentes históricas, cotejar hashes de RC11O/RC11R/RC11S/RC11T y documentar cualquier diferencia. El ZIP JP montado estaba truncado; no fingir que la ISO completa es accesible. recover_rc11t.py es una ruta alternativa si reaparece un RC11T auténtico. No reemplazar archivos ausentes por datos ficticios. Seguir AGENTS.md, preservar recursos y decisiones, y publicar cada nuevo EXE acumulativo como release versionada con método de reconstrucción y hashes; ninguna release completa se declara lista hasta superar los controles exigidos. No publicar ISO o EDAT originales.

## Actualización de recuperación — 2026-12-09

[Auditoría de decisiones y recuperación](AUDITORIA_APROBACIONES_20261209.md). En la sesión actual se leyó el ZIP japonés completo (404886690 bytes) y la ISO íntegra de 854360064 bytes con SHA-256 `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`. Coinciden los 20 rangos originales del manifiesto gráfico y el START_JP.LZS original (5012594 bytes desde 511639552, SHA-256 `16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18`). Se supera el bloqueo del ZIP truncado para esta sesión, no la falta de deltas RC11T. Los registros de Library RC11T/RC11S no permiten materializar sus bytes. La auditoría distingue aprobación, orden de implementación, resultados históricos, pendientes y requisitos de distribución; conserva Axel/créditos, FontB RC04, la corrección RC06 de Adell y el flujo acumulativo de RC11T. No se modifica SOURCE_LOCK histórico ni se declara compilación o nueva release. No se publica la ISO.

La comprobación de ISO y rangos del antecedente anterior no se ha reproducido en la sesión que incorpora las pruebas tipográficas RC11T; queda pendiente corroborarla con registros de ejecución accesibles. No se ha compilado ni ejecutado una nueva candidata.
