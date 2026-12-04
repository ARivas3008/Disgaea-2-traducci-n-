# FontB V91-P02 — integración nativa estática

42 glifos nuevos en celdas 2490–2531, 28 códigos privados F040–F05B, 12 ASCII y dos comillas CP932. Conservadas 2490 celdas, dimensiones, cabeceras y paletas. Cambian fontB.fnt, fontB.ftd y FontB0001.txp; FontB0000.txp intacto. Repertorio visible examinado 156/156; la barra vertical es separador de los 1704 encabezados narrativos, no aparece en las traducciones de sistema. El espacio no requiere celda visible.

START_JP.LZS conserva 5012594 bytes; SHA256 destino a783f04f964689d684b4e4450e306bd463bec67e47cc07c2ea61a10d30e06f60.
ISO visual 05 destino SHA256 14b47085095b7d4ec09520c6baf862540fb53fc6f5c1489b803534e420359432; 26 rangos y 523311 bytes distintos. Hash secuencial y reversión de deltas verificados; no se escribió ISO completa.
18 EDAT japoneses (5 variantes) recompresos; tamaño conservado. Aplicación y reversión DLC 19/19 archivos, incluido PBP anterior. Generación repetida de JSON idéntica localmente.

## Regeneración
Python + numpy, compresor LZS ya publicado; JSON visual04 y DLC visual01 previos necesarios.
```bash
g++ -O2 -std=c++17 tools/lzs_encoder.cpp -o lzs_encoder
python tools/font/v91_p02/generar_fuente.py iso original.iso ruta/visual04.json visual05.json --encoder ./lzs_encoder
python tools/font/v91_p02/generar_fuente.py dlc ruta/ULJS00183 ruta/dlc01.json dlc02.json --encoder ./lzs_encoder
python tools/font/v91_p02/aplicar_dlc.py ruta/ULJS00183 salida/ULJS00183 --patch dlc02.json
```
El paquete local Disgaea2_FontB_V91_P02.zip (2206044 bytes, SHA256 1b8c644c91df0119bc966f34128aaf207209e78764b226c7882a03f86a7c52ea) contiene los parches acumulados. No se distribuyen ISO ni DLC originales. Los JSON grandes permanecen locales. Métricas y códigos privados requieren certificación del motor; no se ha ejecutado PPSSPP ni reinserción narrativa. No betatesting.
