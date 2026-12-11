# RC13D-P06 — Restauración de oficios al componer encabezados (experimental)

Base P05 ba7c8003c74d566534ddc4b1d536f61e3ac7015965c535f12be0aff6aecd2afe; salida P06 2a1376cfbdceebc5ffd49b1484ceaed917b7869e05364e7186f25f338d6b2dd0. EBOOT original P05 fb531b01fbe508f21937f7b9765deeb63012165a989cc7a94b5a75c230996079; salida 339c6f99f38c5d66c0b33b67f2645e530add594f2b6e7889aab064e63fcc17f1.

## Diagnóstico y corrección
- Tablas de origen: campos de 23 bytes; estructura de personaje en ejecución tiene nombre en +936 y oficio en +957. Varias rutas copian 19 bytes (p.ej. 0884f0f8, 088599d0, 088c29a0). No se cambia el tamaño de esa estructura ni el formato de guardado.
- Tres llamadas confirmadas a strcat 08811560 que componen nombre/separador/oficio en buffers locales de 64 bytes: 08908138, 089083c4, 08908e40. Se redirigen a un selector exacto de ocho equivalencias compacta→completa de P02, preservando a0, ra, delay slots y ruta original de concatenación. Para cadenas distintas, se mantiene a1 sin modificar. Se conserva el texto abreviado almacenado: no se afirma restauración en otros consumidores.
- Stub de 88 bytes + 384 bytes de tabla (8*48), 2 bytes de alineación, dentro del segmento existente; se comprueba zona cero y se preservan los bancos. Solo se modifica EBOOT.
- 20 campos internos y 16 externos coinciden con las equivalencias; máximo 33 bytes de nombre/separador/oficio para las identidades auditadas, antes de sufijos; máximo conservador 229 px, sin descontar kerning RC12Y. El ancho disponible de aproximadamente 270 px procede de la captura y no está confirmado por prueba dinámica. Solange 227 px, Vene 194 px, Emeraldia 229 px, Taro 194 px, Hanako 212 px. No se cambia la fuente ni los DLC.

## QA
- Intérprete del subconjunto MIPS, incluidos delay slots: 51 casos (8 equivalencias, 36 campos, 7 cadenas sin coincidencia); todos devuelven la cadena esperada y preservan ra/a0. No equivale a prueba visual del consumidor.
- Comparación completa de ambas ISO: todos los bytes fuera de EBOOT intactos. Go: 4 PASS, 3 SKIP por fixtures privados; el test nuevo usa EBOOT P05 exacto y rechaza una preimagen corrupta.
- Dos instalaciones completas desde ISO japonesa original, con y sin DLC: ambas producen el hash P06 independiente. Los 18 DLC y PARAM.PBP coinciden con los hashes históricos de P02/P05.
- PPSSPP 1.20.4: título, prólogo y transición al escenario de la aldea. Cero coincidencias de ocho marcadores de errores de ejecución/memoria durante el tramo; audio dummy. No se llegó a la interacción con NPC ni a la enciclopedia. Tampoco se certifica desaparición de paliza ni se ha ejecutado el instalador en Windows real.
- Blobs de fuentes verificados iguales a compilados: npc_roles20.go 036fddef58a8b4e85ea92c2e74629f8deffb70ad; npc_roles20_plan.json 8fae78fb01a202118e91eceaa71c50aed8a9ddf3; npc_roles20_test.go 18e5edb697f917c645df679d9230ab064df35f65; engine.go 3fbe3849fba24be8b16a2abc6287dbffab1cc92f; main_windows.go 5fd216521d2c3a915fa765c8bb84a26fd58e9d99.
- EXE 28128768 B SHA a2370ff8c952278642436d1b79a4f8fa2798ff3ec0f2b4f43c51c51b75aa4faf. Respaldo acumulativo 32806097 B SHA d3dc00610ee89b00ab8307e3b127a7fd5426c04b07eb3317e12687db03ed9692. Delta+fuentes 11754 B SHA d488f40fa054b62ec6256da5e9b043fc2e01a359aaa9cfacab3ec48295e474de.
- Próximas prioridades: probar los consumidores exactos, verificar ancho de menús de combate y columnas, paginación P05 y texto persistente, regresar a las 16 capturas. Binarios históricos aún requieren el respaldo local. No fusionar a canónica ni declarar todos los casos resueltos.

runtime_certified=false; release_allowed=false.
