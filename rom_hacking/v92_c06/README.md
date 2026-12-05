# V92-C06 — auditoría previa masiva (no parche)

Se leyeron los originales japoneses: SCRIPTPACK, START base, 18 EDAT y sus cinco variantes. Las 274 claves candidatas C05 tienen coincidencia japonesa comprobada por SHA-256 encadenado de textos. 269 tienen secuencia nativa completa y 257 forma preliminar admisible; esto no equivale a reinserción.

C05 solo publica 81 aceptados, 49 rechazados y 144 sin evaluar en forma agregada. El ZIP histórico exacto fue localizado pero no pudo materializarse por permisos. No se deduce qué claves forman los 193 pendientes ni se tocan las 81 previas. No hay delta, recompresión de salida ni validación PPSSPP. El maestro y main no se modifican.

- QA.json: auditoría y hashes de entrada.
- INVENTORY.json: las 274 claves, no una lista certificada de los 193.
- MANIFEST_MODIFIED.json: vacío, por diseño.
- scope_guard.py: exige ZIP original y nombres de sus manifiestos JSON explícitos, con claves normalizadas. Si el formato histórico difiere, hay que inspeccionarlo antes de adaptar el lector. No aplica cambios.

El ZIP de preflight entregado en el chat contiene el auditor binario ejecutado, huellas y detalle por registro. No incluye archivos comerciales completos. La paginación P04 se evaluó solo como modelo por turno, pendiente de preservar límites y controles nativos.
