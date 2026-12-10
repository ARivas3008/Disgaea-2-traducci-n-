# RC12P — ejecución de QA del 10-12-2026
**Resultado: PASS de reconstrucción exacta; PASS_RUNTIME parcial de arranque/prólogo; certificación integral NO COMPLETADA.** Base fijada: 532dd43a63924a2534fa4f93f6a024acba9c3734. Rama de QA separada, sin merge a canónica ni cambios en el juego.
## Recuperación realmente ejecutada
- ISO JP: 854360064 B, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. EBOOT descifrado por PPSSPP: 630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77. 18 EDAT originales y PARAM.PBP comprobados por rebuild_all.py.
- Artifacts 16135720734 (279 blobs), 16210959120 (289), 16355167249 (32): todos los blobs de sus respectivos manifiestos verificados; pueden solaparse. collect_payloads.py regeneró los 294 últimos registros maestros, 290 cuerpos y 1008 copias, con pin exacto.
- Checkpoints mass, extended, RC08, RC08_aligned, RC04_START, RC10F, RC10I, RC11A/B/C/D/E/F/G/O reproducidos por sus hashes históricos. RC11O: 862767104 B, 0ae0306931827e5a602e6a0f96af42b8ff90163bee20363491c504fa9df400e6.
- RC11S y RC11T START exactos (bd550d934623f2ec213a4fd88af821e4cca386cef152b03efeedc6fb7777e506 y 2e180dce7f34f014692af5a2981f55ebddda74c9f2c1f249be3e8aef599b5135). Se usó el donante US EDAT con hash 7c2a14836466cd48eaadaf2dcfc3392e4c15a98ce61f0d86546a9af19d24fa6a.
- Se escribió START RC11T en una copia privada de RC11O y se ejecutaron las funciones Go applyChapterISOWithoutNames y applyNamesISO. 20 recursos gráficos y renderer verificados. No se recompiló ni ejecutó runPatch/GUI en esta sesión.
- ISO RC12P reconstruida: **862767104 bytes, SHA-256 6b2d7f548e167065ec56587ed8beca5ecf3754f9396900008893a052e31d7160**, igual al informe RECUPERACION_ACUMULATIVA_20261209.md. Sin relleno, sin bypass de audio.
- Los tests Go TestNamesManifest y TestRC12P PASS: 22 IDs, 88 límites de pantalla, márgenes y UV, rechazo de corrupción, idempotencia y localización. La primera fixture negativa de 521000000 B era demasiado corta para la consulta de miembros esperada por el test; se ajustó a 717085268 B, exclusivamente para el caso negativo, y el test completo pasó. No se utilizó esta fixture para el juego.
- DLC: reconstrucción RC11R de 120 claves, 5 variantes exactas; merge_dlc.py verificó 530 registros compartidos por variante y luego se aplicaron fix_vz y normalize_vz_colon. 18/18 EDAT finales:
  - 00–04 da93d4c1bcf12ac2b7f1a5177c702883d87475ed0b41e3b6c44030f5ddf157a4
  - 05–08 0f282d8585d967fe15b3e632cf9fa92b4b1b44ad5e1ccc37bf950728a9b2d759
  - 09–12 8c7e56dfdc681ff83630068eb3cba0ed7f75ee333d19c91dea82a6e51d64590b
  - 13–16 e53bdb3d455814cd19f20dbc4feede9b411894814be45f723694bb8c30a4b933
  - 17 58021973fc565141a612ee7c1c2d94c2b9b73744a68b851c89a6a645e105365c
  - PARAM.PBP 84f9786496dd920b45c68d8b09be96bfaa4886a768193ee38e6272319dbf60d6.
## PPSSPP real, pruebas nuevas
AppImage 1.20.4 SHA-256 661c098e6b7f7610171a57b7c533ce8bba6f2312b71e76d61e850461973eba21. Xvfb 960x544, OpenGL software (Vulkan no disponible), perfil limpio, IgnoreBadMemAccess=False, sin cheats ni bypass en ISO. SDL dummy por falta de dispositivo de audio; audio habilitado en configuración, no evaluable acústicamente. Se modificó únicamente el archivo .env de la copia extraída del AppImage para utilizar SDL dummy.
- Control JP: arranque y menú, cero coincidencias de los cuatro patrones críticos en su log.
- RC12P: arranque y título PASS_RUNTIME; abrir opciones y regresar PASS_RUNTIME. Se intentaron cambios de valores, sin evidencia suficiente de cambio efectivo. Abrir pantalla de carga sin partida (no data) PASS_RUNTIME; guardar/cargar con partida real NOT_RUN.
- Nueva partida y comienzo del prólogo español PASS_RUNTIME. Se observaron el primer rótulo y un bloque posterior de cuatro líneas en español, centrados y sin recorte evidente en estas capturas. Avance lento en software GL, no medición de rendimiento. No se terminó el prólogo ni se alcanzó el ritual 101 en esta sesión. La prueba histórica de ritual en el informe de recuperación sigue siendo evidencia histórica, no una nueva prueba.
- Log de RC12P: 0 Bad memory access, 0 Bad execution, 0 outside ISO, 0 Stopping emulation, 0 ATRAC_NO_DATA, 0 UNKNOWN_FORMAT; SHA256 bc3e80f007c8ad99980c76a81d54b6012e7de6d0b8874597e270c7ad771595e2. El emulador y Xvfb se cerraron.
## Incidencias y pendientes
| ID | Severidad | Estado |
|---|---|---|
| UI-JP-01 | Localización | Menú principal permanece en japonés (observado). |
| UI-JP-02 | Localización | Menú de configuración permanece en japonés (observado). |
| QA-AUD-01 | Bloquea certificación | Sin salida acústica; no se puede certificar BGM, efectos ni voces. |
| QA-CAMP-01 | Bloquea certificación | No se recorrieron episodios 1–13, Axel, finales ni postgame. |
| QA-DLC-01 | Bloquea certificación | 18/18 estáticos, no activados en PPSSPP en esta sesión. |
| QA-VIS-01 | Bloquea certificación | 22 nombres / 17 carátulas + FIN: comprobación estática, no visual exhaustiva. |
| QA-DIST-01 | Bloquea distribución | No se ejecutó instalador Windows. |
No se encontraron errores críticos nuevos en el tramo ejecutado; no significa ausencia global de errores.
## Evidencias
Capturas 960x544 (entregadas al usuario, no recursos comerciales publicados):
- título ffccef6401e0faf07e457782f9fe3dbae37704c2569dafea0db12f6a26a0ec35
- opciones c7968a20397ac4d906ddf01416567c50f3ff5d90d85b00f542a9a5db451d8cea
- carga vacía c7eb81bfd1363dfe0f4700e71e2c88296a17e278ff621de6c1d11a2a7a04dca6
- cursor nueva partida a63c2e0fc47d5839f29780f5c0b1a471b6e1945da481d694bd11dd9afcb3fefb
- prólogo posterior e18e84471db8d8ff91a7fafa365f41a8b01fcf65c61848ae9398935c5cd29e64
ZIP de evidencias RC12P_QA_evidencias_20261210.zip: 3411049 B, SHA256 8d53d4b9b7bda3f1128e23056576f316ec82bfbbc70f0b3ea4e7866a5d02cd6d. Contiene capturas, logs y README, no ISO, EBOOT ni EDAT.
## Cierre
Revisar MATRIZ_CERTIFICACION.md; no marcar PASS_RUNTIME casos no ejecutados. No se declara beta final ni 100% de estabilidad. release_allowed=false. No se cambia la rama de integración hasta aprobación.
