# V92-C03 — Reinserción narrativa consolidada (30,99 %)

528/1704 bloques del maestro reinsertados estáticamente, uno parcial. Se añaden 157 registros START base y siete textos propios de DLC. 142 de los 157 registros base se propagan por identidad exacta de evento y cuerpo a las cinco revisiones DLC; los otros 15 tienen texto distinto, siete cubiertos por el nuevo lote específico y ocho aún pendientes. Se conservan al menos las páginas nativas originales, los prefijos y sufijos de cada registro, con reversión de los deltas y cotejo de texto. 18 candidatos base y dos DLC quedan bloqueados porque el ajuste reduciría páginas originales. Se mantiene el modelo provisional de ancho 272 y tres líneas. El glifo ':' sigue pendiente después de V91.

Se ejecutaron ambos aplicadores locales sobre originales ULJS00183; el SCRIPTPACK acumulado C02 conserva sus 2722 registros, START base alcanza 297 y cada variante DLC 289. Los cinco START y los 18 EDAT se reconstruyeron y verificaron por hash y descompresión. No se incluye ISO, fuente ni archivos comerciales completos en GitHub. El ZIP de deltas acumulativos se entregó en el chat, con SHA-256 en QA.json. El plan y COVERAGE.json registran los bloques exactos; no confundir reinserción estática con funcionamiento en PPSSPP. No hay ISO final.

Para usar el ZIP extraído con Python y g++:

```sh
python apply_scriptpack.py original.iso SCRIPTPACK_C03.DAT --iso
python apply_start.py --start original.iso --iso --dlc ULJS00183 --output salida_c03 --allow-experimental
```

Usar los originales exactos, no salidas de C02. El siguiente objetivo es procesar escenas de estructura más compleja, controles, y las variantes de texto pendientes.
