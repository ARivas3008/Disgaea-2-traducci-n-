ANM — extracción estática ULJS00183
ISO SHA256: afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55
ATLAS.tsv: 3416 registros de planos, offsets relativos al miembro descomprimido.
QA.json: resumen de ejecución. No contiene imágenes ni recursos comerciales.
extraer_atlas.py: idéntico al blob publicado en tools/anm/extraer_atlas.py.
Para regenerar, clonar el repositorio ARivas3008/Disgaea-2-traducci-n- y ejecutar
python tools/anm/extraer_atlas.py original.iso salida_anm
Requiere Python, NumPy, Pillow y tools/auditar_iso.py del mismo repositorio.
--png genera candidatos locales, no prueba su selección por el motor.
No modifica ISO ni parches acumulativos. No implica traducción ni betatesting.
