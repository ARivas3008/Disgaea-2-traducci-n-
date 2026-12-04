# V91-P01 — Integración tipográfica nativa (prototipo)

Base editorial: V90-P09, commit 58792330096cc3aced7da89865e54f5e29682b8f.

## Comprobaciones previas de integración

- 1.704/1.704 encabezados narrativos coincidentes (1.584 base, 120 DLC).
- 6.108 registros de sistema únicos y con siete campos TSV.
- Sin diferencias en el orden de los marcadores seleccionados: ＄＃§￥㍉①②③④⑤⑥⑦⑧⑨⑩⑪⑫□△○×.
- 1.682 bloques con diferencias en el número de líneas editoriales. No equivale a una diferencia en la segmentación nativa.
- Estimación preliminar mediante repertorio de caracteres incompatibles: 1.608 bloques narrativos y 2.705 entradas de sistema afectados. No es una certificación de codificación binaria.

## Entrega

- [Generador Python](crear_glifos_v91.py): reproduce los cambios sobre una copia local de la fuente original, verificada por SHA-256.
- [Manifiesto](glyph_manifest.json): 31 glifos, códigos, métricas e identificadores; hashes del recurso original y modificado.
- [Instrucciones](LEEME.txt).
- [Vista previa](preview.svg): representación SVG de las matrices de 14 × 14 y sus 16 niveles de alpha recuperados de la vista PNG local; etiquetas recreadas. El generador produce además el PNG original localmente.

![Vista de los 31 glifos](preview.svg)

## Alcance

Se conservan 2.490 celdas anteriores, incluidos los índices originales y las paletas de ambos TXP. Los 27 códigos privados F040–F05A y cuatro ASCII son asignaciones de prototipo. No se certifica la representación en el motor, ni el ancho, la recompresión LZS, la reinserción ISO o el betatesting PPSSPP. El ZIP de origen disponible localmente estaba truncado, aunque START_JP.LZS fue recuperado y verificado. No se distribuye la ISO, ni el START_JP descomprimido, ni las fuentes completas del juego. La auditoría editorial no se altera.
