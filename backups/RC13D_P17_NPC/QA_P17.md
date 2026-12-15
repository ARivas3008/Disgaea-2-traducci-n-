# RC13D-P17 NPC — títulos de personajes: candidata experimental

## Base y salida
- Base P16A ISO SHA-256: 01bb78cbcd8ffdab5a0832f507f2056c5d0b0c53e14ac24ef4f70a2be87d3642 (862767104 bytes).
- P17 ISO SHA-256: dc41df8340b716922cbdd71abe4532fe17c4e98c9bce6fdd53b6b6429a4f4c0d (862769152 bytes).
- P17 EBOOT SHA-256: 08dacd31083cfffc12f51c848a4f4ca274254407c78490be756792031c0823f6 (3715632 bytes).
- Helper 556 bytes: 52b17818d885923a6f57823abff696a4002efc0da8117d05195ae51aa55ecb23. Fuente Git blob 735ed0e81d59f199562767591d4661789306bd43, verificada idéntica a la local.
- Se amplía el cuarto PT_LOAD existente con el helper en 08d46300 y se modifica el volumen ISO9660 en un sector de 2048 B, incluidos ambos endian del tamaño de volumen y EBOOT. EBOOT conserva LBA 419459. Los otros 46 archivos tienen los mismos LBA, tamaños y bytes (comparación íntegra de ambos archivos ISO por recursos). No se reubica ningún recurso. No se ha certificado la región de memoria para toda la ejecución.

## Inventario y rutas
START_JP.LZS/char.dat: 500 registros de 246 B; CHAR.DAT: 396 de 258 B. Nombre en +0 (23 B), título en +23 (23 B) y código en +46. Se cotejan 896 títulos y 84 tokens exactos de 8 bytes correspondientes a 36 IDs del banco de P16A. Ningún texto, nombre, atlas o banco es modificado. START_JP.LZS SHA 53f7ec5877c3777114ed9767ccbc1b9cd5e4ce77e5e21a5967f3fffa450a8fab, CHAR.DAT SHA c1bd89eb94adde62dde130f04ff15809bd2c49f45acfcc0ccc57ba1cd85ea186.

- Ruta A: 08925af0 mide nominalmente, 08925b24 dibuja +23 del registro. Marco x19..329, nombre x27 y17, otras filas y34/y51, lista desde y115. Modelo anterior: 81 registros exceden x329. P17 intercepta únicamente la llamada al renderer, mide título y nombre en s1+4, ancla derecha x321 y exige 8 px entre los dos. En caso contrario propone fila y68, x27. 7 registros del inventario nominal requieren esta fila. La elección de y68 se basa en las filas de texto inspeccionadas; no demuestra que el sprite u otros elementos nunca interfieran.
- Ruta B: 08934208 dibuja +23 desde x314 y25, con las filas de información contiguas y8/y42/y59. Modelo anterior: 24 registros exceden x480. P17 conserva y25 y x314 cuando cabe hasta x464, si no mueve x a 464 menos el avance. 51 registros se desplazan para respetar margen de 16 px; mínimo x226. No se ha certificado visualmente la zona a la izquierda ni el resto de elementos gráficos.
- Helper conserva color, escala, puntero de texto, registros preservados, pila y retorno. Reconoce tokens exactos delimitados con NUL. Tabla de 36 avances, medida 089215f0 para texto directo. El fallback de tokens desconocidos o textos compuestos no equivale a expansión completa y no garantiza que títulos arbitrarios o DLC quepan. No se ha afirmado cobertura de otros consumidores.

## QA
1792 simulaciones del helper MIPS compilado (896 registros x 2 rutas), 1792 PASS, 0 FAIL. 7 cambios de fila A, 51 movimientos B, extremo derecho máximo 464. 42 casos adicionales de marcadores malformados, desconocidos y nombres sintéticos: PASS para preservación de argumento y retorno, no para render real. Se simulan las llamadas nativas a medición y renderer mediante stubs; se verifica el código, no el juego. El script publicado reproduce la lógica de las pruebas locales, no se ha vuelto a ejecutar desde la copia remota.

PPSSPP 1.20.4: se cerraron las dos instancias anteriores y arrancó P17 en una instancia aislada, con presentación inicial visible y log Booted. Captura P17_PPSSPP_arranque.png SHA a7cf017fcd65f572deffa5a913e9ca2820f6c2f466ee097181e1256dfe5cc92a. No se alcanzó la escena NPC, menú completo ni se probó la Asamblea, DLC o Windows. Candidata experimental, no release. No se generó EXE nuevo.

## Reproducción
Conservar P15Z y P16A; reconstruir la cadena previa desde la ISO original. rebuild.py es herramienta interna de desarrollo que exige P16A exacta y compila npc_layout.s con LLVM. No es el parcheador de distribución y no se debe entregar como tal. test_npc_layout.py exige la misma base y comprueba geometría. No se distribuye ISO ni ELF comercial completo.
