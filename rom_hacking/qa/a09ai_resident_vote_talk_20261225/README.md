# A09AI — revisión experimental acumulativa
Base A09AH; salida VCDIFF para la ISO japonesa original ULJS00183. Este directorio contiene únicamente código y resultados de comprobaciones; no incluye ISO, estado de PPSSPP ni recursos gráficos originales.
- Copia residente de 9003 en START_VM_JP.LZS: sincroniza tres UV y 32 transformaciones con la corrección ya presente en ANMPACK. Paleta 4bpp original, dimensiones y demás frames conservados.
- Tres apariciones del contador de enemigos quedan abreviadas; 122 a 77 píxeles para las dos que aún estaban pendientes.
- 223 grupos de TALK corregidos (252 filas por encima del tope de 55 glifos); 18 tablas, 48.782 filas de banco y 13.414 inline auditadas. Las páginas intermedias de los grupos intervenidos usan tres filas; diez páginas netas adicionales por restricciones de ancho y memoria.
- Yukimaru: una única página de tres filas, 50/52/54 glifos. Reformulación mínima para respetar los 112 bytes por fila.
- Zombi: diagnóstico del estado suministrado. El recurso 2030 de 124752 bytes está íntegro en RAM (0x08723fe0), registrado (0x099f3800) y una instancia activa lo referencia (0x08dae6dc); secuencia 1001. La causa de invisibilidad todavía no está demostrada. El estado fue creado en PPSSPP v2.0.2, no carga en v1.20.4 (SaveStart v6).
- Archivo derivado completo reconstruido y SHA-256 comprobado; arranque local en PPSSPP v1.20.4 confirmado. Sin prueba visual del voto ni del zombi. No se tocó el EBOOT, audio o DLC.
Dependencias: scripts de las revisiones precedentes (reflow_ag.py, native_b.py, fix_vote.py, probe_more.py, etc.) y exact_lzs compilado. Ejecutar fix_ai.py ISO_JP A09AH.xdelta A09AI.xdelta.
