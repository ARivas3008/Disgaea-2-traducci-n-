# V92-P06 — Reinserción masiva de conversaciones simples

Ensayo local real sobre SCRIPTPACK original de ULJS00183. Se inspeccionaron 1.999 registros de forma nativa simple, agrupados en 159 pares evento/texto distintos. Se cruzaron 159 entradas del maestro con los registros representativos de talk01 y talk17. 117 cumplen las condiciones editoriales conservadoras; 42 se excluyen para revisar segmentación, controles o espacios especiales.

## Resultados
- 117 textos únicos (incluye los 11 de P05, no sumarlos otra vez).
- 1.514 registros nativos reinsertados en 17 TALK, incluyendo campaña de Axel.
- 85 grupos caben en una página; 32 requieren dos. 416 páginas extra al contar todas las copias.
- 12.634 otros registros de los TALK modificados y los 17 recursos hermanos intactos.
- SCRIPTPACK reconstruido: 3.400.331 bytes. SHA-256 en QA.json. Se mantiene cada prefijo, terminador y el resto de registros; las copias se agrupan por ID de evento y cuerpo binario completo.
- 2 textos (26 ocurrencias nativas) contienen ':' cuyo glifo no está mapeado en V91; se conserva el texto, no se certifica su representación. El espacio ASCII de glifo 0 no se considera error visual por sí solo.
- Modelo provisional de 272 px y 3 filas; no se certifica en motor ni el avance con círculo.

## Uso desde raíz
```sh
python rom_hacking/v92_p06/reinsert_simple.py SCRIPTPACK.DAT START_JP.LZS P06_QA_local.json --allow-experimental --output SCRIPTPACK_P06.DAT
```
PLAN.json fija las 117 claves y huellas; el reproductor verifica los bytes JP exactos contra el maestro y el SHA-256 de salida. Sin --output genera solo informe. El ensayo local se ejecutó con lógica equivalente y los textos del maestro transferidos, con huella de secuencia cotejada; el CLI publicado aún no se ejecutó de extremo a extremo. No se distribuyen binarios comerciales. P06 sustituye el subconjunto de P05, no combina la prueba independiente del evento 101.

## Control de cobertura
COVERAGE.json clasifica las 1.704 entradas del maestro por estado. Los 117 del lote y el evento 101 independiente son pruebas estáticas, no entradas certificadas en PPSSPP. No sumar copias nativas al denominador editorial. Los marcadores se inventarían para revisión P08, no se interpreta su función. P07: escenas múltiples y alineación de grupos; P08: variables, elecciones y tutoriales; P09: mapeo START/DLC; P10: consolidación y verificación. Ninguna de esas fases se declara terminada por este informe.
