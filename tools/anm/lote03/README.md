# ANM lote 03 — criba masiva y reinserción aislada

Se revisaron siete hojas de contacto de los 849 planos únicos, con una CLUT candidata por plano elegida por número de colores activos y contraste. Se registran 61 candidatos (142 ocurrencias); 788 planos sin texto evidente en miniatura no equivalen a conservación certificada. 22 atlas de créditos ya tratados en anm8312.dat comparten índices originales con anm8608.dat y anm8429.dat: no se reeditaron sin recuperar Visual 05. Quedan 31 candidatos de revisión detallada, un plano START parcialmente editado en Referencias 02 y la certificación de las combinaciones CLUT/fotograma.

## Ediciones ejecutadas
50 filas editoriales (58 ocurrencias de filas): prólogo 11, carta de Hanako 20, deseo de poder 3, nombres geográficos 12, dos palabras animadas divididas en 4 piezas. Traducción directa del japonés; nombres geográficos cotejados con V90-P05 A1 y V90-P06 C, otros términos contextualizados. No se modifica el maestro editorial; la terminología de ま人 y los términos nuevos requieren cotejo ulterior. CUL/PABLE y F/IN quedan expresamente provisionales por composición animada y no se cuentan como cierre definitivo. Tipografía aproximada, no idéntica. El texto se rasteriza y cuantiza a la paleta nativa, preservando dimensiones, cabeceras, CLUT, referencias y píxeles fuera de las zonas de edición. Atlas 584 tiene paletas múltiples: se usa el primer banco de la primera CLUT como referencia de rasterización, la visibilidad/composición final de las variantes no se certifica.

7 planos únicos, 10 ocurrencias, 9 miembros ANMPACK. 156911 bytes decodificados y 287845 índices modificados. Se recompresó anm9004.lzs a los 3314 bytes originales con el encoder existente. El parche D2-XOR-1 tiene 10 rangos y 157595 bytes ISO distintos; se aplicó a una copia de la ISO original, se releyeron los nueve miembros y la tabla NISPACK, se revirtió hasta SHA-256 original exacto. La copia temporal se eliminó; no se distribuye ISO. Sin betatesting.

## Regeneración
Desde la raíz del repositorio con Python, NumPy 2.3.5, Pillow 12.3.0, fuentes DejaVu con los hashes exigidos:
```sh
g++ -O2 -std=c++17 tools/lzs_encoder.cpp -o lzs_encoder
python tools/anm/lote03/generar_anm03.py original.iso ANM03.json --fonts /usr/share/fonts/truetype/dejavu --encoder ./lzs_encoder
python tools/aplicar_parche_visual.py original.iso ANM03.iso --patch ANM03.json
```
Se ejecutó la función regenerate con el extractor publicado y funciones equivalentes del auditor cargadas en memoria; el JSON regenerado fue idéntico al local. No se ejecutó el CLI completo en un clon. El parche aislado se verificó con un aplicador local equivalente, no con el CLI de aplicar_parche_visual.py. Destino SHA256 a5a067ebabcacd449afac48f61ad7be9cde39b161a7a9f82a87a018fd7e755e7. No aplicar sobre Visual 05 ni sobre otro parche; este lote no los contiene. La consolidación requiere verificar no solapamiento y hashes de origen. V92-C02 se preserva y no se mezcla con este lote.

## Archivos grandes del ZIP local
| archivo | bytes | SHA256 | blob Git |
|---|---:|---|---|
| CRIBADO_ATLAS.tsv | 166028 | c97a11cd9d7f98820e7d10802dba42f061a17fa7530c3af4c58ced426331af20 | 8e6ac8331b974a469286e6eb8149a9aac25b785a |
| OCURRENCIAS.tsv | 282011 | 90f610c7a1774680f03f170bc42b5ad37894f932a674183505ecebd05147b850 | c0c0fa1fe8377f9ecd3daa2a162e84c44d42ceda |
| parche_ANM03_aislado.json | 197369 | 33adc87b0afcb0024c9f392fb633f7336f6a41e8a0aa367df623493ec2c50776 | 93ae6ae855202c28b08be503e1ee8441edd87619 |

Estos tres archivos se entregan localmente; no se afirma su publicación. El generador y las tres tablas pequeñas reproducen el parche. El catálogo de candidatos y QA se publican también. No se distribuye arte original ni fuentes tipográficas.
