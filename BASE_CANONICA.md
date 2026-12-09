# Base canónica V94 — punto de recuperación de desarrollo

Conserva el historial completo de main, el maestro V90-P09 íntegro, fuentes y planes históricos presentes, la corrección RC06 y el motor proporcional RC04–RC07. No certifica integración total ni un parche distribuible.

## Referencia editorial

- script/master/GAME_SCRIPT_MASTER.json, blob 95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45: 1704 bloques narrativos (1584 base + 120 DLC), 6108 entradas de sistema.
- translation/es/revision/DISGAEA2_Game_Script_ES_DLC_V90_P09.txt y rom_hacking/v94_rc06/EDITORIAL_OVERRIDE.json: aplicar la única corrección aprobada de la raya inicial de Adell. No retraducir ni sustituir el maestro.
- Conservar FontB RC04, espaciado proporcional, perfil RC05 340 px / 101 bytes incluido NUL / 3 filas, paso 112 bytes; falta auditoría global de límites.

## Reconstrucción exacta comprobada

Desde la raíz, con Python 3.11+, numpy y g++ C++17, usando la ISO japonesa original y su EBOOT original descifrado mediante PPSSPP:

    python rom_hacking/v94_canonical/rebuild_checkpoint.py ORIGINAL.iso EBOOT.ELF RC07.iso --diagnostic

La ejecución local desde el artefacto de fuentes GitHub 16014026287 reprodujo el SHA-256 exacto 5ca0a87a34755df03a14744f036d595ca946e52fa600b12c5627c46b564021be. Incluye 21 bloques completos estáticamente, 35 grupos del ritual y 20 NPC (260 copias). No incluye todas las integraciones históricas de sistema, gráficos ni DLC.

## Integración masiva experimental

    python rom_hacking/v94_canonical/build_mass_narrative.py ORIGINAL.iso EBOOT.ELF MASIVA.iso QA.json --diagnostic

Compilación ejecutada: 910/1704 bloques insertados, 6008 registros físicos en 18 recursos TALK, los 21 anteriores preservados. 674 bloques base y 120 DLC pendientes. Conserva las posiciones originales de miembros SCRIPTPACK y recompresión START comprobada. El banco tiene 2817 filas únicas; la candidata falla en arranque por falta de memoria al reservar pilas de audio de 81920 bytes. No sustituir RC07 por ella. El banco pequeño (32 bloques, 22 grupos del ritual comprobados en memoria) demuestra viabilidad limitada.

Los 18 EDAT y PARAM.PBP japoneses se localizaron y verificaron por hash; no se distribuyen. Siguiente trabajo: banco con memoria acotada, controles nativos, glifos faltantes, alineaciones y DLC. Mantener cobertura individual, sin omitir texto para caber.

Ver rom_hacking/v94_canonical/QA_CANONICAL.json. El inventario NARRATIVE_INTEGRATION_INVENTORY.json contiene las 1704 claves, cotejadas contra el resultado local, y distingue RC07 de la compilación masiva. No publicar ISO, EDAT originales ni instalador de producción hasta superar AGENTS.

## Continuación RC08

[Avance RC08](rom_hacking/v94_rc08/README.md): 1035/1704 bloques estáticos, banco en disco, 18 EDAT reconstruidos. La rama base-canonica-v94 conserva el punto original.

## Punto de recuperación vigente RC12F

La rama [`base-canonica-acumulativa-rc12f`](https://github.com/ARivas3008/Disgaea-2-traducci-n-/tree/base-canonica-acumulativa-rc12f) reúne las fuentes históricas, los recursos gráficos acumulativos, el prólogo aprobado y el ejecutable gráfico disponible. Consultar su [inventario y estado de recuperación](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/base-canonica-acumulativa-rc12f/recovery/RC12F/README.md). Utilizarla como base de desarrollo, no como release acumulativa certificada. El EXE completo sigue pendiente de reconstrucción de los deltas anteriores.
