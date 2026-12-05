# V92-P05 — Reinserción por lotes de NPC y auditoría de cobertura

Continuación del criterio V92-P04. Se prueba la reinserción en los registros originales de SCRIPTPACK.DAT sin tocar el guion editorial ni rediseñar la fuente. El modelo de ancho/alto sigue siendo provisional (272 px, 3 líneas, avance 14 menos byte alto FTD); no es una medición en PPSSPP.

## Resultado real
- 11 entradas únicas del maestro cotejadas con el texto japonés exacto de talk01_jp.dat.
- Cada una tiene 13 copias con el mismo ID de evento y el mismo cuerpo binario completo.
- 143 registros reinsertados en 13 TALK, 12.140 otros registros de esos recursos intactos y 21 recursos hermanos intactos.
- 10 textos caben en una página; uno necesita dos. Se conserva el terminador original, prefijo y datos ajenos a las cadenas. Reestructuración de índices TALK y alineación NISPACK verificada.
- SCRIPTPACK de salida: 3.367.076 bytes, SHA-256 en QA.json. No se distribuye el binario original ni modificado.
- El ensayo se hizo localmente con implementación equivalente y 11 entradas transferidas del maestro; el CLI general publicado no fue ejecutado de extremo a extremo.

## Reproducción
Desde raíz del repositorio, extraer SCRIPTPACK.DAT y START_JP.LZS de la ISO original ULJS00183:
```sh
python rom_hacking/v92_p05/batch_npc.py SCRIPTPACK.DAT START_JP.LZS prueba.json --probe --allow-partial --output SCRIPTPACK_P05.DAT
python rom_hacking/v92_p05/batch_npc.py SCRIPTPACK.DAT START_JP.LZS cobertura.json
```
El segundo comando audita los 1704 bloques e intenta solo el subconjunto seguro de NPC de un grupo. Reporta bloqueos explícitos; no certifica que todos se puedan insertar. La primera modalidad verifica el hash exacto del ensayo antes de escribir la salida. Las copias de un mismo evento solo se propagan si el cuerpo completo es idéntico; se rechazan traducciones contradictorias. No instalar estas pruebas como versión final.

## Límites
El avance es parcial e independiente de P03/P04. La paginación dinámica de variables, elecciones, voces, múltiples turnos, escenas complejas y talk00 del START/DLC sigue pendiente. No se ha validado el botón de confirmación, el motor, las dimensiones ni la fuente en ejecución. El 100% solo se alcanzará después de cubrir los 1704 bloques del inventario narrativo, sus copias y variantes, validar los textos de sistema pendientes y probar el resultado en PPSSPP. No contar las 143 ocurrencias como 143 entradas editoriales únicas.

## V92-P06 — Paginador compartido
El lote NPC importa `layout` directamente de `../v92_p04/apply_layout.py`; ya no mantiene un segundo algoritmo. Conserva sus filtros específicos, métricas, alcance y hash esperado de `--probe`. Los resultados históricos no se presentan como una nueva ejecución del CLI. La integración acumulativa con el evento 101 y la validación PPSSPP continúan pendientes.
