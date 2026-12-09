# RC12F — preflight del acumulativo, 2026-12-09

Resultado: PASS parcial de integridad de entradas gráficas; BLOCKED de aplicación acumulativa y PPSSPP. No se libera una nueva versión.

## Pruebas realizadas en esta sesión

- Se obtuvieron del repositorio los manifests chapter_overlay.json (blob e22cd4dbb5510da887af06bdd0945ea25df0c110) y approved_prologue.json (blob 22eb70aa119a55751edc4b840bcbee7c392efcb7).
- Se decodificaron los 20 XOR activos (Base64, DEFLATE/zlib con comprobación Adler-32), sustituyendo el registro histórico del prólogo por el RC12F aprobado, sin duplicar el rango. 20/20 longitudes y cantidades de bytes no nulos coincidieron. No hay solapamientos.
- En el entorno local se extrajo en streaming el prefijo real del ZIP JP montado (343441408 bytes; cabecera anuncia 404886462 bytes comprimidos y 854360064 descomprimidos). Se recuperaron 792743440 bytes de ISO; EOF DEFLATE=false; faltan 61616624 bytes de ISO. No se rellenó ni se generó una ISO falsa.
- Se calcularon SHA-256 de los 20 rangos originales en ese prefijo auténtico. Coinciden 20/20 con los manifiestos. No se aplicaron los XOR a los originales ni se calcularon hashes de destino: el entorno de ejecución local no tiene acceso directo al árbol GitHub.
- El intento git ls-remote desde el entorno local falló por resolución DNS. El conector GitHub sí permite leer y publicar fuentes.

| Recurso | Bytes XOR | Bytes modificados | SHA original y estructura XOR |
|---|---:|---:|---|
| name.txp | 32848 | 9347 | PASS (provisional) |
| bg220.txp | 82640 | 5252 | PASS |
| bg120.txp | 82640 | 5594 | PASS |
| bg130.txp | 82640 | 5110 | PASS |
| bg230.txp | 82640 | 4258 | PASS |
| bg180.txp | 82640 | 5418 | PASS |
| bg190.txp | 82640 | 5278 | PASS |
| bg110.txp | 82640 | 5172 | PASS |
| bg170.txp | 82640 | 5505 | PASS |
| bg210.txp | 82640 | 4238 | PASS |
| bg140.txp | 82640 | 5658 | PASS |
| bg830.txp | 82640 | 5867 | PASS |
| bg200.txp | 82640 | 4460 | PASS |
| bg820.txp | 82640 | 5333 | PASS |
| bg810.txp | 82640 | 6446 | PASS |
| bg840.txp | 82640 | 5721 | PASS |
| bg160.txp | 82640 | 4259 | PASS |
| bg150.txp | 82640 | 5299 | PASS |
| FIN | 8192 | 2178 | PASS |
| Prólogo RC12F | 131072 | 44250 | PASS |

Prólogo: rango 610682240, destino declarado b42fcd5829a0f24c9e4143a22cf490d41a1ad746fd3b7cf73eeeff128d086d36. El hash de destino es referencia de manifiesto, no medición nueva.

## Bloqueo del acumulativo

engine.go lee assets/manifest.json antes de aplicar base, fuente RC11T, gráficos y DLC. Las consultas al conector para assets/manifest.json y assets/base.d2p.gz devolvieron 404. No se dispone de acumulativo ejecutable completo para esta prueba; siguen pendientes los deltas de fuente y DLC del inventario de recuperación. El ZIP JP de esta sesión vuelve a estar truncado, independientemente del antecedente de acceso completo de otra sesión.

No se ejecutó PPSSPP con RC12F; tampoco se probó el EXE en Windows. Las pruebas históricas de RC11T se mantienen diferenciadas. No se altera ninguna aprobación, no se incorpora bypass de audio, no se distribuyen ISO ni EDAT. Se requiere recuperar los assets y la ISO íntegra antes de probar arranque, diálogos, 17 carátulas, prólogo, FIN, menús y DLC. release_allowed=false.
