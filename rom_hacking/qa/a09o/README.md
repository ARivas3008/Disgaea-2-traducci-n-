# A09O — Conejo según el máster de TALK

## Regla de localización

A petición expresa del usuario, **toda localización (texto o gráfico) debe
contrastar primero los términos con el máster español de TALK y el glosario
vigentes del proyecto**, y con el japonés original. Las otras ediciones
son referencias secundarias, no fuentes terminológicas que reemplacen al
máster. Para un rótulo gráfico, conservar el estilo nativo y adaptar el
tratamiento según el original (ウサギ = Conejo; ウサギさん = Señor Conejo).

Fuente contrastada: `translation/es/DISGAEA2_Game_Script_ES_DLC.txt`,
blob `864a239afcd362c7add47dd773ced943882a22ad`, epílogo 1 CM140,
evento 111, talk01_jp.dat registro 948, línea 892; 31 intervenciones con
«Señor Conejo» y ninguna con «Usagi». No se modifica el máster.

## Corrección

A09N ya había localizado las 18 variantes físicas de ANMPACK, pero
13 de ellas tenían «Usagi». A09O las corrige a «Conejo», sin añadir
honorífico al rótulo (ausente en la placa japonesa). Las cuatro placas
de Axel, la variante sin placa izquierda y las 18 placas de Pleinair
se conservan exactamente.

Edición nativa de píxeles e índices: se reutilizan los contornos de n/e
y el punto y cuerpo de i; C/o y el gancho de j se adaptan manualmente al
mismo raster, altura y perspectiva. No se sustituye el tipo gráfico por
una fuente externa, ni se usan imágenes generadas por IA. La paleta,
alfa, UV, offsets y todo píxel fuera de la región del nombre se conservan.

## Reproducción y QA

Usar Python 3, NumPy y Pillow. En este directorio:
- `../JP.iso`: ISO japonesa original.
- `A09N.iso`: ISO generada por el xdelta acumulativo A09N.
- `inputs/`: xdelta A09N.
- `../a09e/native_b.py`, `../a09e/vcdiff.py`, `../inspect_iso.py`:
  dependencias del proyecto.

Ejecutar `python conejo.py` y `python compose_delta_o.py`.
El explorador `python scan_plates.py A09O.iso` extrae una vista de las 18
variantes para verificar localmente. Los informes QA_CONEJO.json y
QA_DELTA.json registran hashes, regiones y pruebas. Se comparó la ISO
entera byte a byte y se comprobó el resultado del VCDIFF acumulativo
sobre la ISO japonesa original. Solo cambian los 13 planos de textura
en las regiones del nombre; los DLC A09M siguen sin requerir cambios
(la auditoría A09N ya comprobó que no contienen estos atlas).
No se certifica ejecución de la escena en PPSSPP ni se modifica el
resto de problemas de traducción o transiciones.
