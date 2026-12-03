# V19 — Verificación de atribuciones heredadas

Fecha: 2026-12-03. Universo fijo: 3.977 filas ETIQUETA_PREVIA de V12. Se conserva V12 intacta.

## Resultado

3.648/3.977 (91,73 %) corroboradas estáticamente; 3.022 nuevas respecto a las 626 V18. Pendientes: 329.

| Método | Filas |
|---|---:|
| Coincidencia 05 | 2039 |
| Alias Rozalin | 568 |
| Etiqueta gráfica 08 | 601 |
| ID primario +76 | 178 |
| Alias y rol | 180 |
| Revisión DLC | 82 |
| Total | 3648 |

Pendientes: 176 retratos no resueltos; 77 sin ancla; 66 huellas fuente repetidas; 8 discrepancias Champloo; 2 anclas múltiples. No se corrige silenciosamente さかきばら a チャンプル: queda como discrepancia para revisión editorial.

## Hallazgos

- `TXPPACK.DAT/name.txp`, SHA256 ff90b02a0ee46615a3711318e09f59164c52c1b81faf1b9c6f0451b192d1344c: textura de 256x256, 4bpp lineal, cabecera 16 bytes, paleta RGBA 16 entradas, píxeles desde +80. 22 etiquetas en dos columnas de 128x16; el orden 1..22 coincide con los IDs 08 observados en las 601 intervenciones. No se ha trazado todavía el renderizador.
- `char.dat`: separar ID primario +76 de referencia al retrato +78 (uint16 LE, 246 bytes por registro). Título desde +23. No fusionar ambos espacios de identificadores. Los roles genéricos, como Prinny, no equivalen a nombres individuales.
- 82 casos DLC corroborados con el mismo ID primario, índice de char, registro, evento, cabecera y primera línea en revisiones posteriores que revelan los nombres.

## Integridad

Blob V12: 6963f71f995f9180c6c5d6ab6672159a416ec49b.
Blob guion JP: 432745937bc609b6cb23f56b2adc2e2eda58ac2f.
Como el contenedor no pudo resolver github.com, se transfirieron 3.977 huellas FNV-1a32 de revisión, archivo, registro, evento, offset decimal, primera línea y el índice de etiqueta por separado. Se rechazaron huellas repetidas y anclas múltiples; 3.832 anclas únicas cotejadas con huella FNV-1a64 agregada independiente 0ecf828bcdd7df82, concordante en ambos entornos. Huella de bytes fuente: 9ad1f5786cf6bd9b. Máscara de corroboración publicada: 6423ce2ed1d0096b. FNV no es criptográfico. El paquete local contiene evidencia detallada y SHA256 nativos.

[Tabla de auditoría V19](ATRIBUCIONES_HEREDADAS_V19.tsv): ordinal base cero dentro de ETIQUETA_PREVIA, claves V12 y resultado estático. SHA256 del ZIP local de evidencias: bddb9f136558f1031d018f09913f03077b118bc15a3924369f5606a39b6441e5.

## Límites

La corroboración del nombre, alias, título o etiqueta gráfica no demuestra identidad física de la voz ni ejecución en todas las ramas. Los 176 retratos restantes necesitan asociación independiente. Los 145 casos de anclas ausentes/repetidas/múltiples necesitan alineación por secuencia. Las ocho discrepancias se mantienen pendientes. No se ejecutó PPSSPP ni se modificó la ISO, los diálogos o V12. No se afirma 100 % de certificación.
