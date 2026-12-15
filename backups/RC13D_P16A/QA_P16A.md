# RC13D-P16A — sufijo de aprobación y carteles multilínea

Base P16 exacta: 7b11f5fa4003f58b8e5234f290e05df528b24388a1340aeaee81f8d2320cf020.
ISO P16A: 01bb78cbcd8ffdab5a0832f507f2056c5d0b0c53e14ac24ef4f70a2be87d3642, 862767104 bytes.
ELF P16A: 5811a6aff19411a2152a3fec9e58ce18da0876e55dc2b4649c2ce25eac5f6f35, 3715056 bytes.
Helper compilado: abccd1967f5debef2ca1d83485431929d2d90227b8dd6cecdf177f2414ecb0c9, 1772 bytes.
Fuente publicada: blob Git 3b9b0748c13b85a3146cab09f9a4bb8df2bf8e82 (coincide con la fuente local).
La ISO conserva tamaño y ubicación de los otros recursos: el ELF ampliado termina 16 bytes antes del final de la ISO. Se actualizan e_phoff, tamaño del cuarto PT_LOAD y tamaño de archivo ISO9660; no se mueve el resto.

## Regresión detectada en P16
El sufijo conocido de aprobación evitaba las divisiones especiales. Ocho IDs desbordaban el ancho de PSP (480 px). Se ejecutó el código original P16 en el simulador para reproducirlo.

| ID | P16 px | P16A px | filas de título/sufijo |
|---|---:|---:|---:|
|1126|481|340|2|
|1133|502|361|2|
|1580|537|396|2|
|1582|591|450|2|
|1589|487|346|2|
|1591|486|345|2|
|1619|648|306|3|
|1621|673|307|3|

La tabla muestra el estado (a1=1, a2=1, ambos flags=0). Se conservan los tokens entre comillas, las divisiones anteriores para 1619/1621 y el sufijo íntegro (el espacio de separación se convierte en salto visual). El marco conserva y=58 y alturas 40/57/74. La rutina retorna la base y=58/75/92 para la fila de estado y cursor nativos. No cambia el medidor global.

## QA
- 2784 simulaciones del helper compilado (87 referencias x 2 sufijos x 2 x 2 parámetros x 2 x 2 flags). 2784 PASS, 0 FAIL. 128 casos de dos filas, 32 de tres, máximo 480 px. Se comprobaron llamadas a marco, líneas, coordenadas, registros preservados y sufijo. Las funciones nativas son stubs; no se simulan las fuentes ni el renderer real.
- PPSSPP 1.20.4 cargó la ISO P16A y mostró presentación de Nippon Ichi y pantalla de aviso japonesa. No se certifica que haya llegado al menú, ni la escena real de Asamblea. No se probó un arranque completo aislado (existía otra instancia del emulador).
- Los títulos directos, las referencias no inventariadas y los sufijos desconocidos siguen pendientes de cobertura visual; no se garantiza que el fallback siempre quepa en pantalla. El helper ampliado no tiene certificación global de colisiones de memoria.
- La candidata no es una release. No se ha generado nuevo EXE Windows autónomo; no se verificaron NPC, DLC, Windows ni partidas reales.

## Reproducción
Recuperar P15Z desde el EXE original aportado, reproducir P16 y ejecutar el script interno rebuild.py con P16 exacta como entrada y un destino nuevo. El script compila layout.s con LLVM y exige los hashes exactos. test_layout.py reproduce la lógica de las simulaciones; la ejecución local se hizo con la misma lógica antes de publicar estos scripts, no se ha ejecutado nuevamente la copia remota. No se incluyen ISO ni ELF comerciales completos. Mantener P15Z como recuperable; P16A no está aprobada.
