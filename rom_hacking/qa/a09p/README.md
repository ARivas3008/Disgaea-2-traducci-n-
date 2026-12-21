# A09P — concordancia terminológica con el máster V91-P03

## Fuente prioritaria

El máster estructurado es `script/master/GAME_SCRIPT_MASTER.json`, junto
con sus vistas ES/JP. La narrativa ya usaba «Señor Conejo» y «Tiburón»,
pero el consolidado V91-P02 mantenía tres usos de «Usagi» en sistema.
Se corrigieron los tres registros en nuevos TSV source, y se regeneró
el máster V91-P03 con las seis fuentes fijadas. Se incluyeron además
las 79 correcciones editoriales exactas previamente registradas en A09L
(en especial Director), para que una recompilación no revierta esas
decisiones. No se cambió el japonés ni las claves de los 7.812 registros.

## Cambios binarios

- START_JP: mitem.dat, registro 492, campo 1; solo la cadena y su NUL.
- EBOOT: ~@0498@~ y ~@1036@~; actualizar también los dos valores del
  caché de anchuras comprimido de 10 bits (rutina activa verificada).
- 18 DLC, cinco variantes físicas: actualizar mitem.dat 492, campo 1;
  el título usa el mismo banco de EBOOT y la habilidad DLC «El conejo
  y el tiburón» ya era correcta. Extensiones NISPACK y START conservadas.
- ANMPACK: dos variantes de créditos con «Directora» → «Director»,
  eliminar solo la a terminal, conservar CLUT, UV y todos los otros píxeles.
- Se comprobó que las 18 placas A09O ya son correctas y que las dos
  variantes gráficas del reportaje dicen «Gran río Daros / EN VIVO». No
  existe en esas dos variantes un rótulo personal separado para Tiburón.
  No se inventó un rótulo ausente del original. La revisión de 79 candidatos
  JP/USA cubrió las diferencias visibles de las 502 texturas emparejadas
  que pudo analizar el comparador en ANMPACK/SHORTANIMEPACK/CUTINPACK.
  Se conservan las 17 restantes imágenes diferenciadas de origen que
  no son errores de nombre verificados (sprites o ilustración).
  No implica OCR de cada recurso del juego: nueve geometrías y dos claves
  no se emparejaron, y pueden existir imágenes no diferenciadas JP/USA.

## Reproducción

Con los recursos originales en privado y las mismas dependencias de A09O:
- JP.iso en el padre, A09O.iso local, inputs/xdelta A09O y ZIP A09M.
- Compilar `g++ -O3 ../a09b/exact_lzs.cpp -o exact_lzs`.
- Ejecutar `python sync_terms.py`, después `python compose_delta_p.py`.
- Ejecutar `python guard_terminology.py A09P.iso /ruta/GAME_SCRIPT_MASTER.json /mnt/data/Disgaea2_A09P_DLC_ES_18_EDAT.zip approved_atlases.json`.

Para publicar futuros parches, ejecutar el guard sobre sus artefactos
finales y resolver cualquier discrepancia antes de publicar. El guard
contrasta cuatro claves de sistema, 31 intervenciones de Señor Conejo,
referencias de TALK al banco activo de Tiburón, términos prohibidos
(contexto del actual máster), 18 placas, las dos variantes del reportaje
y todos los DLC recibidos. No reemplazar automáticamente nombres
propios distintos como Samed. Una modificación de un atlas aprobado
exige nueva inspección visual y actualización deliberada del hash.

La verificación xdelta reconstruyó la ISO byte a byte; se comprobó
también la integridad ZIP de los 18 DLC. No se certifica la escena exacta
en PPSSPP ni la totalidad de textos gráficos del juego.
