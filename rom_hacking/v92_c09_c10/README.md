# V92-C09/C10 r03 — estructuras narrativas complejas

Estado estático: **40/210 (19,05%)**, 20/121 native_shape_blocked y 20/89 turn_count_mismatch. 170 pendientes. 14 elecciones, 10 escenas, 16 demos internos. Los 210 localizadores se verificaron contra archivos japoneses originales: 158 SCRIPTPACK, 28 START base y 24 específicos de DLC. 145 registros SCRIPTPACK, 17 START base y 5 copias DLC modificadas. Reversión exacta del SCRIPTPACK, seis START y 18 EDAT; cinco revisiones DLC. No se modifica el maestro ni se realiza merge a main.

- INVENTORY.json: 210 claves asignadas y 1494 exclusiones.
- PLAN.json: 23 bloques SCRIPTPACK, alineación JP→ES contra maestro fijado.
- START_PLAN.json: 17 bloques START, alineación contra el mismo maestro.
- QA.json: resultados, hashes, límites y SHA del ZIP.
- reinsert_complex.py: aplicador SCRIPTPACK del repositorio.
- apply_start_delta.py: entrada START/DLC (requiere START_DELTAS.json del ZIP r03 entregado en el chat).

El ZIP contiene los deltas, auditoría por registro, aplicadores independientes verificados, código de reconstrucción LZS, extractor de ISO y SHA256SUMS.txt. SHA-256: `41bcf4ae1e7f7c41d8ae423307d289c120cc3aff7ce0bc1e844ce7a6b8a9e138`.

El código independiente se ejecutó sobre datos originales y verificó recuperación exacta; los wrappers del repositorio no se ejecutaron en un checkout local. Las métricas 272 px/3 filas son provisionales, la fuente no se integró y no se certificó PPSSPP. No se recuperaron los aplicadores ni los binarios acumulados anteriores C03/C04/C05; no se certifica integración acumulativa. Los 16 demos son registros internos, no escenas jugables confirmadas. Los 170 bloques restantes no se contabilizan como terminados. No se distribuyen ISO ni archivos originales completos.
