# Lote visual 04 — ULJS00183 v1.02

Tres TXP editados: bg301 y bg801 (YO ♥ AXEL), bg307 (Por favor, permanezcan a la espera.).
Conserva cabecera, paleta, tamaños e índices fuera de rectángulos. Fondo restaurado por interpolación local; banda de contraste en bg307, tipografía aproximada.

Parche acumulativo: 26 rangos, 216349 bytes distintos; SHA-256 destino 07a1d69f293583c123719fa47a14acaf61e04ad9c8f73a85282aa3ffea11e04f.
El generador se comprobó localmente: salida idéntica byte por byte al JSON acumulado con la base visual 03.
[Generador](../tools/generar_visual04.py) y [catálogo](../translation/es/graphics/visual04/FONDOS_REVISION_DETALLE.tsv).

Regenerar: python tools/generar_visual04.py original.iso regenerado.json --base-patch ruta/visual03/parche_visual.json
Sin --base-patch genera únicamente las tres ediciones nuevas, sobre la ISO original.
Dependencias: Pillow 12.3.0, NumPy 2.3.5, OpenCV 4.13.0 y fuentes DejaVu Serif y Sans con hashes exigidos.
El paquete acumulado local Disgaea2_Edicion_Visual_Nativa_04.zip tiene SHA-256 30554a132d6f6685feb572f3244ba6317b8f867f061f010fa442cd68ec58d1e6. El ZIP, JSON acumulado y tablas extensas de ANM no se transfieren en este commit; el generador sí se publica.

## Cobertura
16/16 candidatos inspeccionados a resolución original: 3 editados, 4 conservados, 9 pendientes de lectura, clasificación o subtítulos.
565/565 contenedores de animación leídos, 1323 bloques externos, 514 hashes de última sección distintos (no equivale a cantidad de atlas); 0 errores de límites y offsets. No constituye inspección visual exhaustiva.
Mapas y DLC siguen pendientes de revisión visual. No se genera una ISO completa ni se realiza betatesting. No se incluyen imágenes originales.
