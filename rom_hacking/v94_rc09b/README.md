# V94-RC09B — Enganche de diagnóstico del intérprete narrativo

Continuación de RC09. El script no traduce ni sustituye intervenciones todavía: instala una traza MIPS persistente que registra contexto, cursor, código de instrucción y campo de selección, antes de la lectura original del opcode. El retorno conserva las instrucciones desplazadas. Se ha verificado en PPSSPP el evento 101 y la correspondencia de 9/9 instrucciones con el registro original de talk01_jp.dat (índice 920, offset 0x29CEB).

## Reproducción

```sh
python rom_hacking/v94_rc09b/opcode_trace.py ORIGINAL.iso EBOOT.ELF RC09B_TRACE.iso --diagnostic
```

Emplear el ELF descifrado original, no un EBOOT cifrado o de otra revisión. La ISO resultante se utiliza exclusivamente como sonda; no sustituye la candidata acumulativa RC08. Leer el búfer en RAM en 0x08D3F880, 4112 bytes, sin modificarlo: cabecera de cuatro uint32 little-endian (contador, magia, tamaño de registro, capacidad); después 256 registros de cuatro uint32. Si el contador excede 256, conservar los últimos 256 en orden circular. El índice de selección observado no equivale por sí solo al índice maestro.

## Próximo requisito de RC10

1. Trazar opcode 01 y límites reales de intervención, comprobar identidad de registro y cursor antes de redirigir.
2. Implementar una intervención de prueba mediante un búfer acotado alimentado por el banco español; preservar el opcode de continuación nativo y restaurar el cursor original exactamente al consumir la intervención. Mantener fallback al original ante incertidumbre.
3. Preservar paginación y fuentes RC04–RC08, comandos, variables y acciones de menú. Las cuatro rutas de expansión identificadas estáticamente se documentan en QA_OPCODE_TRACE.json; sus valores y tamaños deben verificarse dinámicamente.
4. Ejecutar pruebas de restauración de cursor y ausencia de desbordamientos antes de ampliar por lotes. Verificar la corrección de alineación de FontB sobre la candidata acumulativa y probar DLC por separado.

No se añaden bloques a la cobertura certificada: 1035/1704 estáticos, 669 pendientes. No se publica ISO ni ELF del juego. Véase QA_OPCODE_TRACE.json para hashes, evidencia y limitaciones.
