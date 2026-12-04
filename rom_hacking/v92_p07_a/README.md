# V92-P07-A — Escenas con múltiples interlocutores, voces y animaciones

Prueba binaria real sobre SCRIPTPACK original, independiente de P06/P06-B y P05-event101. Se alinearon los turnos editoriales JP/ES de los eventos 102 y 103 con los grupos nativos de TALK. Las secuencias completas aplanadas se cotejaron con el maestro fijado mediante FNV-1a y cada grupo JP se comprobó con bytes CP932 exactos. No se modificaron bytes externos a los grupos seleccionados: retratos, comandos opacos, voz/animación, terminadores originales. No se afirma haber interpretado todos los comandos.

- Evento 102: 26 grupos reinsertados, 34 páginas. Dos grupos (23,24) se conservan íntegros por el control 0B intermedio del mensaje de incorporación al equipo. P08 debe resolverlo. El resto de la escena está reinsertado.
- Evento 103: 33/33 grupos reinsertados, 41 páginas, texto completo.
- Total 59 grupos, 75 páginas, 16 continuaciones candidatas. Máximo 272 unidades de ancho, tres filas, hipótesis previa de FontB; no se insertan páginas mientras quepan más líneas.
- 968 registros restantes de talk01 y los 33 recursos hermanos intactos. Reversión exacta de los deltas, relectura completa de TALK y NISPACK. SCRIPTPACK aumenta de 3.362.798 a 3.363.958 bytes. Hashes en QA.json.
- Persiste el glifo ':' no mapeado. No se certifica la visualización, ni el botón círculo.

## Reproducción
```sh
python rom_hacking/v92_p07_a/reinsert_scenes.py SCRIPTPACK.DAT START_JP.LZS informe.json --allow-experimental --output SCRIPTPACK_P07A.DAT
```
Sin --output solo informe. El ensayo se ejecutó localmente con implementación equivalente, el CLI publicado no se ha ejecutado de extremo a extremo. Se distribuye solo código y metadatos; no ISO ni recursos completos. No combinar directamente estos archivos de prueba. P07 sigue en desarrollo; P08 debe conservar el mensaje especial y comprobar variables/elecciones. P09 y P10 no iniciadas en esta entrega.
