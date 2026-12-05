# V93-U02 — Originales verificados y auditorías recuperadas

Fecha: 2026-12-05. Continuación de V93-U01, sin cambios al guion maestro ni a los aplicadores históricos.

## Ejecución real
- ZIP japonés extraído íntegramente: 854360064 bytes, CRC correcto y SHA-256 idéntico al fijado en S01.
- 18 EDAT de ULJS00183 y PARAM.PBP extraídos con libarchive de ULUS10461.7z; todos coinciden con los hashes S01. No se usaron los EDAT estadounidenses.
- Recompresión real con el código C++ S02 de los seis START originales: cuerpo y cabecera exactos, sin referencias solapadas.
- Regeneradas las cinco tablas V91-P02: sus hashes Git coinciden exactamente con los cinco esperados en recuperar_historicos.py. También se generó SONIDO_EXTENTS.tsv (sin pin histórico en ese aplicador).
- Auditoría: 47 archivos ISO, 1112 miembros NISPACK (612 LZS, 500 RAW), 287 mapas, 969 componentes, 224 texturas y 11 extents de sonido.

[Manifiesto de evidencia](ORIGINALS_QA.json).

## Reproducción en un clon con originales locales
```sh
PYTHONPATH=tools python tools/anm/lote08/recuperar_historicos.py original.iso .
python -m unittest discover -s rom_hacking/v93_u01 -p 'test_*.py' -v
python rom_hacking/v93_n01/apply_narrative.py original.iso DLC_JP salida_n01
python rom_hacking/v93_u01/merge_cumulative.py original.iso DLC_JP salida_n01 salida_u01
```

Usar directorios de salida nuevos, Python sin -O, numpy y g++ C++17. El primer comando recupera las cinco tablas exactas en audits/recuperacion. La compilación N01 debe coincidir con NARRATIVE_QA.json; U01 debe detenerse si detecta un conflicto. No modificar los manifiestos para forzar el paso.

## Límites
El entorno ejecutó la auditoría y recompresión con copias transcritas de los fuentes recuperados mediante el conector GitHub; no pudo clonar el repositorio (DNS). Los cinco TSV se recuperaron localmente; los blobs no estaban disponibles por la API Git y no se han subido sus contenidos íntegros en este commit. Se entregan aparte en el paquete de auditoría y el procedimiento reproducible permite restituirlos. No se ejecutaron los aplicadores completos N01/U01 ni PPSSPP en esta sesión. No hay ISO acumulativa nueva ni incremento de cobertura editorial/binaria. No se distribuyen originales ni DLC.
