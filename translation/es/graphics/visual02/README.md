# Disgaea 2 Portable — lote visual 02 acumulativo
ULJS00183 v1.02. Este parche sustituye al visual 01; aplicar a la ISO ORIGINAL, no a la ya parcheada.
```
python aplicar_parche.py original.iso disgaea2_visual_es.iso
python aplicar_parche.py disgaea2_visual_es.iso restaurada.iso --reverse
```
Original: afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55
Destino: 70bf2554e0b52279f763103b19e1f4c5f2580d8b9f291876847803437302803a
23 rangos no superpuestos; 199323 bytes modificados frente a la fuente, de ellos 23818 del lote 02.
17 rótulos en 5 TXP; 4 de ellos en START_JP.LZS y START_VM_JP.LZS.
Las paletas, cabeceras y dimensiones se conservan. Se verificó identidad de los píxeles fuera de los rectángulos editados. Se comprobó la descompresión íntegra de ambos LZS y la identidad de 47 de sus 51 miembros; los cuatro restantes son las texturas previstas.
Recompresión localizada: 6 tramos delimitados por tokens LZS originales; se proporciona lzs_encoder.cpp (compilar con g++ -O3). El programa recibe entrada descomprimida con historial inicial, salida de tokens sin cabecera, byte escape, tamaño objetivo incluyendo 16 bytes, longitud de historial. Se ajusta el tamaño mediante expansión de coincidencias válidas, no mediante datos ficticios. El parche ya generado no necesita compilador.
Aplicación y reversión ejecutadas con salida 0 y hashes exactos. No se ejecutó PPSSPP.
Previsualizaciones estáticas del lote 02. Tipografías aproximadas, abreviaturas por espacio. ANT./DEL., POB., POD. y CONTRA requieren cotejo final con el contexto de ejecución. Se preservan acrónimos de estadísticas, logos, símbolos y controles. Los 7 registros de NOTICIAS_CATALOGO.tsv son propuestas de subtítulos contextuales, no integrados ni contabilizados como ediciones. bg315 tiene inscripciones adicionales pendientes. Otros gráficos, DLC y subs siguen pendientes; no constituye traducción integral.
