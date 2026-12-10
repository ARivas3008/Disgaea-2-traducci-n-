# RC12P — recuperación acumulativa real (2026-12-09)

La prueba previa de gráficos sobre ISO JP quedó rechazada como acumulativa. En esta revisión se recuperaron la ISO íntegra y todos los originales DLC (incluidos en la carpeta ULJS00183 del archivo proporcionado ULUS10461.7z). Sin rellenar bytes, sin omitir audio ni sustituir EBOOT por el original.

## Fuentes y reconstrucción reproducible

- Artefactos GitHub Actions 16135720734 (RC11O fuentes), 16210959120 (RC11R fuentes, 289 blobs verificados), 16355167249 (RC12P recuperación, 32 blobs adicionales verificados). Workflow nuevo commit ffca593ceeeceb08717aae290b8ddfb989166da7.
- ISO original 854360064 bytes SHA256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55; EBOOT descifrado en PPSSPP SHA256 630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77. 18 EDAT y PARAM.PBP originales contra todos los pins históricos.
- build_mass_narrative.py, rebuild_all.py, collect_payloads.py, beta/recover_base.py ejecutados. Checkpoints mass, extended, RC08, RC08_aligned, RC04_START, RC10F, RC10I, RC11A, B, C, D, E, F, G, O coinciden con hashes históricos. Los 294 bloques finales se reconstruyeron con hash fed7d90541b238f951a66823d2623ec61f704eb53ef20c6bca8bc83e9958d0d4 (290 cuerpos, 1008 copias).
- RC11O completo: 1584 claves base instaladas; 862767104 bytes; SHA256 0ae0306931827e5a602e6a0f96af42b8ff90163bee20363491c504fa9df400e6. Delta base.d2p.gz regenerado con make_delta.offset_delta: 6186907 bytes, SHA256 7878612e110d8b621311b7fe01dbb5c77e9a44ae8aceb4b80e1028cdc932d164, idéntico al antiguo parcheador.
- RC11R: 120 claves DLC y 18/18 EDAT contra QA_NATIVE.json; merge_dlc.py incorpora 530 registros compartidos por variante; cinco destinos coinciden con QA_BETA.json.
- FontB: fix_vz.py sobre START de RC11O con donante US SHA256 7c2a14836466cd48eaadaf2dcfc3392e4c15a98ce61f0d86546a9af19d24fa6a; RC11S START coincide con bd550d934623f2ec213a4fd88af821e4cca386cef152b03efeedc6fb7777e506. normalize_vz_colon.py ejecutado sobre base y cinco variantes DLC. Conservación de todos los demás miembros START. RC11T base START 4886896 bytes SHA256 2e180dce7f34f014692af5a2981f55ebddda74c9f2c1f249be3e8aef599b5135. No se recuperó el EXE histórico RC11T para cotejar el hash completo de sus assets; sí se ejecutaron fuentes exactas y pins RC11S.
- Código Go real chapter_overlay.go y names_overlay.go ejecutado sobre el START RC11T, luego runPatch completo con la ISO original y 18 DLC. 19 rangos históricos + nuevo atlas RC12P y bloque MIPS, todos verificados. La ISO final y los 18 DLC generados por runPatch coinciden byte por byte con las reconstrucciones independientes. No se alteró ningún byte fuera de los rangos autorizados respecto a RC11O.

## Candidata acumulativa

ISO: 862767104 bytes, SHA256 6b2d7f548e167065ec56587ed8beca5ecf3754f9396900008893a052e31d7160.
PACK: db3c6660948b747eb9f8e027e40b0262d82d7ddf75680c8eb2030fc628e7ad0a (idéntico RC11O).
EBOOT: 1bbfaf4dde2c9499e7485510dcdf5b975124c0e523926ec633d21de0567055ca (solo bloque RC12P de 236 bytes difiere del RC11O).
DLC finales:
- IDs 00–04: da93d4c1bcf12ac2b7f1a5177c702883d87475ed0b41e3b6c44030f5ddf157a4
- IDs 05–08: 0f282d8585d967fe15b3e632cf9fa92b4b1b44ad5e1ccc37bf950728a9b2d759
- IDs 09–12: 8c7e56dfdc681ff83630068eb3cba0ed7f75ee333d19c91dea82a6e51d64590b
- IDs 13–16: e53bdb3d455814cd19f20dbc4feede9b411894814be45f723694bb8c30a4b933
- ID 17: 58021973fc565141a612ee7c1c2d94c2b9b73744a68b851c89a6a645e105365c

## PPSSPP real

PPSSPP 1.20.4, ISO completa, sin bypass de sonido, IgnoreBadMemAccess=False, salida de audio desactivada en el emulador. Menú, nueva partida, prólogo español RC12F, texto aprobado «vez» y ritual evento 101. Se ven simultáneamente los rótulos RC12P y los diálogos españoles de Adell (dos intervenciones) y Mamá (una intervención completa); transición correcta. Cero coincidencias de Bad memory access, Bad execution, outside ISO o Stopping emulation en log de la sesión. No se afirma prueba acústica.

Hashes de capturas reales:
- menú ffccef6401e0faf07e457782f9fe3dbae37704c2569dafea0db12f6a26a0ec35
- prólogo vez 4af4e845dfc26e9d6e5dc0c0845b4a76bc226bc0643a2405f8d069748b7c091a
- Adell primera a39c5f57efacc1d7a1ac82f8e192ee2d793effa52f2daeaa06f98be153d0a43e
- Adell segunda 562bab5710490bdf95b68c4e20da2e60589e039d943ef619a208b3587edc40d3
- Mamá 679ff715af3787364d7d52fe225fafb3954c2a716f4a2d2e5dc0c0845b4a76bc

## Respaldo y limitaciones

Se entrega al usuario el ZIP de recuperación con deltas (sin ISO ni EDAT originales o modificados), fuentes y QA: Disgaea2_RC12P_Respaldo_acumulativo.zip SHA256 9e477352087963f304e52352e2f0ba1ee58535114cca0b25757b1984ed0c3504. CLI Windows x64 autónoma compilada con el mismo motor probado en Linux: Disgaea2_RC12P_Recuperacion_CLI.exe, 27120640 bytes SHA256 1234239c07f0dd55be758f02faf171cbdc5e42a227df80ed5f011b025aa021b4. La CLI no es la GUI anterior: background.png histórico no recuperado; no se probó en Windows. Deltas DLC y fuente se regeneraron con offset_delta (distinta representación de delta, mismos recursos de destino verificados). No se almacenan binarios comerciales ni deltas grandes en GitHub; se registra la reproducción y los hashes. Conservar copia del ZIP y EXE. Los 20 nombres restantes, las 17 carátulas y FIN en su escena y DLC gameplay aún no certificados; menú y cartel de aldea siguen JP. Rama de desarrollo; no modificar la canónica ni declarar release_allowed=true.
