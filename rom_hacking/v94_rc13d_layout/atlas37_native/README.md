# Atlas 37 — EN VIVO (edición aportada por el usuario)

Estado: BINARIO_AISLADO_OK. No se ha incorporado al parcheador acumulativo RC13D-P14/P15.

- Ficha p025, original JP/EN idéntico LIVE, 128 × 32, 8 bits, swizzle 1. Archivo recibido p025_Atlas_37.webp RGBA SHA-256 47acd85ea0985a6baa1ccb530b9aab70f3ffff4c74a983a15f3fb4339060989a. No se ha usado IA ni se ha redibujado el rótulo del usuario.
- Los originales del ZIP se cotejaron contra el CLUT y los índices reales de las cuatro ocurrencias de la ISO JP. Todas tienen el mismo plano y CLUT. El WebP altera colores fuera del texto: se conserva el original fuera del rectángulo exclusivo [16,2,86,17], se cuantizan solamente los píxeles opacos de esa región a las entradas opacas del CLUT original por distancia RGB. Transparencia idéntica, fuera de máscara idéntico, paleta intacta y swizzle reversible. PNG local Atlas37_ES_nativo.png SHA-256 1a8c4619214cbff1e20d203030e68e958ebafdc0d46b82a0083cbacc69f77c2b. La selección del rectángulo y cuantización son decisiones técnicas.
- Cuatro miembros: anm8709.dat bloque 6, anm8808.dat bloque 2, anm8609.dat bloque 3 y anm8908.dat bloque 2, plano 0 en todos. 982 bytes por plano; total 3928. Delta reversible y hashes en overlay.json.
- Prueba real en copia de ISO japonesa de control que contiene atlas 22+142, SHA-256 entrada a8e48972c06fc2ab1bf5d96fbd32dbd2f8297e351d88b80815a67b79d6e5cdee, salida 54b6919c3b43aa47d369b8931bf2359bdea346cd1ca4e34e034dddcc3f4ce2ca, 854360064 bytes. Comparación integral de entrada y salida: 3928 diferencias, todas dentro de los cuatro planos; atlas 22 y 142 sin cambios. 
- stage_layer.py protege cuatro preimágenes/CLUT y verifica destino; la versión subida del script todavía no se ejecutó. No es parcheador de distribución.
- Pendientes: acumulativo real P14/P15, validación visual PPSSPP, posibles copias adicionales fuera de las cuatro inventariadas. No se publica arte comercial ni ISO.
