# V55 — Cierre de reconstrucción TXP

Se resuelve el único recurso pendiente de V53, CommonColor.txp, y se repite la prueba de los 224 registros de TXPPACK.DAT (220) y NISGFX.DAT (4) directamente sobre d2_audit.iso (854360064 bytes), cotejando los SHA-256 individuales con V53_NISPACK.tsv.

## Formato comprobado
Cabecera de 16 bytes: ocho uint16 LE. Ancho y alto en 0x0 y 0x2. El campo de 0x4 (16 o 256 en estos archivos) distingue índices de 4 u 8 bits; el campo independiente de 0x8 especifica el número real de entradas RGBA de 4 bytes. Los índices empiezan en 16+4*n. En 4 bits se lee primero nibble bajo. Se preservan todos los campos auxiliares de cabecera sin atribuirles semántica no demostrada.

CommonColor.txp: NISGFX registro 0, offset ISO 508102656, 1108 bytes. Cabecera 80000800000100001100010000000100. 128x8, índices de 8 bits y 17 entradas de paleta: 16+68+1024=1108 bytes. Se usan 15 índices distintos (1–15); las entradas 0 y 16, transparentes, se conservan aunque no se usen. SHA-256 original y reconstruido: 023e07047fda218ee076388e9402bef515d6fb0384a39a3a39260bed09efe7c8. SHA-256 plano RGBA: f183a7b15eac8fa4e934f06a8c3357d3a7c456ec650f4982245d7a352ce73f9c.

## QA ejecutado
| Variante | Cantidad |
|---|---:|
| 8 bits, 256 entradas | 221 |
| 4 bits, 16 entradas | 2 |
| 8 bits, 17 entradas | 1 |
| Total | 224 |

224/224 hashes fuente coincidentes con manifiesto, 224/224 reconstrucciones binarias idénticas, 224/224 PNG RGBA exportados y releídos píxel a píxel, cero claves duplicadas, 13107584 píxeles, 13296708 bytes TXP. El round-trip utiliza cabecera, paleta original y plano de índices decodificado, no PNG por sí solo. Se verificó integridad del ZIP de entrega local (224 PNG, script, manifiesto V53, QA V55, README). No se publica el contenido gráfico propietario en GitHub.

Decodificador: [tools/txp_v55.py](../../../tools/txp_v55.py), commit 682f49bd933f4684f4b20c718225cdfdd4166a83. Uso: python txp_v55.py game.iso V53_NISPACK.tsv output_dir (Pillow). El manifiesto V53 y QA por recurso están en ZIP entregado al usuario. La ISO se abre solo en lectura.

## Alcance
Reconstrucción de los 224 TXP inventariados: 100%. No implica identificación semántica completa de gráficos, edición/reinserción, prueba de representación GPU en PPSSPP o cierre de otros formatos o auditoría cultural. No se modifica la ISO ni guiones.
