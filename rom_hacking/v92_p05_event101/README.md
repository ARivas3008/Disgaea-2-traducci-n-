# V92-P05 — Evento 101 completo, reutilizando V92-P04

Se importa directamente `layout` de `../v92_p04/apply_layout.py`. No se modifica la lógica P04, ni el maestro, ni la fuente. Se preserva la división original en grupos de presentación, aprovechando primero el ancho y filas disponibles. Cada espacio que coincide con un salto se representa mediante el salto; unir las líneas con espacios recupera cada grupo exacto. No se introduce un separador de página delante del control 0B no certificado.

## Resultado local real (prueba estática)
- Evento CMP02/101, talk01_jp.dat registro 920: 22 turnos editoriales, 66 líneas JP, 35 grupos nativos completos.
- 42 páginas resultantes: 28 grupos conservan una página y siete necesitan una continuación adicional.
- 272 unidades candidatas de píxel por línea, tres filas, misma hipótesis de avance de P04.
- Registro de 2774 a 3249 bytes, archivo TALK de 202734 a 203209; SCRIPTPACK de 3362798 a 3363273.
- Otros 969 registros y 33 recursos intactos. Reversión exacta por offsets reubicados de los 35 deltas. Se mantienen todos los bytes externos a los grupos originales y sus terminadores.
- La frase de Adell «Si tanto necesitas años de vida, ¿por qué no usas los míos?» ocupa una sola página de dos líneas (246 y 211 unidades).
- Auditoría adicional de fuente: el carácter ASCII ':' tiene índice de glifo 0 en V91-P01; se conserva el texto y se marca como bloqueo visual independiente. No se rediseña la fuente en esta entrega.

La lógica equivalente a P04 se ejecutó localmente sobre SCRIPTPACK recuperado y la fuente V91. El plan de 35 grupos se obtuvo y cotejó por turnos desde el maestro fijado; el reproductor importa P04 literalmente y verifica los hashes de salida. El CLI completo de GitHub aún no se ejecutó de extremo a extremo.

## Reproducción
Desde raíz, con archivos locales de origen verificados:
```sh
python rom_hacking/v92_p05_event101/apply_event101.py SCRIPTPACK.DAT START_JP_V91_P01.dec SCRIPTPACK_EVENT101_TEST.DAT --allow-experimental
```

No se distribuye el SCRIPTPACK original ni reconstruido completo. No se ha integrado en la ISO. La semántica de 02 y el botón círculo, dimensiones y métricas deben validarse en PPSSPP. El alcance es un evento completo de 1704, no la traducción final del juego. Los restantes grupos deben tener correspondencia nativa explícita; no aplicar automáticamente a elecciones o variables, ni a campos de menús. Ver [QA_EVENT101.json](QA_EVENT101.json) y [EVENT101_PLAN.json](EVENT101_PLAN.json).
