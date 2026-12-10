# RC12Q — recuperación de audio y narrativa (diagnóstico, no distribución)

## Control original recuperado

- ISO JP: 854360064 bytes, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55; coincide con RC11O.
- SOUND_01_JP.DAT: offset 654737408, 199557121 bytes, SHA-256 21ff9ee1c89f2e531fe64a3cfbed55e7dd5fe4c6d3dd208ba4c1147411d5ce6f.
- SOUND_02_JP.DAT: offset 854327296, 16385 bytes, SHA-256 b45a109066fe5dc7b9932e0d3be775355f2c9859268878b41971d2204faef33b.
- SCRIPTPACK original: SHA-256 9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812. START original: 16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18.
- PPSSPP 1.20.4, Xvfb/OpenGL software, SDL dummy: arranque original y avance hasta pantalla de título animada, sin bypass MIPS. Recuento del log observado: 0 outside ISO, 0 Bad memory access, 0 ATRAC_NO_DATA, 0 UNKNOWN_FORMAT, 0 Stopping emulation. Audio audible NO probado; no se certifica juego completo. Captura SHA-256 011ca183c3656f1c7dd59e5c7e02575f9eac83cfef961fe52362a808f942dee9. Log SHA-256 5299a5fd9502eb649d87df98f9bce88a14a8d8bcf0370d3858032e04b52a2c09.

## Narrativa

- Artefacto de fuentes RC11R recuperado de Actions (ID 16210959120): SHA-256 46bb91e3a52c7e40c4c05e30e5c7df955f9d07d8642c2c4f6838f2c1bcb8cfba.
- 289/289 blobs coinciden con SOURCE_MANIFEST.json. Maestro GAME_SCRIPT_MASTER.json: blob Git 95feb2905f2f15e8c5ab4dd67d56ef2b9c945a45.
- Ejecutado collect_payloads.py de RC11O sobre ISO original. 83 narrativos + 37 menús + 73 dinámicos + 101 finales = 294 claves, 290 cuerpos distintos, 1008 copias físicas. Payload local de 3722020 bytes con SHA-256 fed7d90541b238f951a66823d2623ec61f704eb53ef20c6bca8bc83e9958d0d4, exactamente el histórico. No se publica payload ni archivos comerciales.
- No se reconstruyó RC11G (1290 claves anteriores) ni RC11O acumulativa. El artefacto contiene fuentes, no el delta binario acumulativo. No se recuperó el EXE RC11T ni los DLC japoneses necesarios para reproducir la cadena histórica. El ULUS10461 corresponde a USA, no a ULJS00183. No sustituir la base acumulativa por una compilación parcial.

## Puerta de aceptación

tools/verify_audio_narrative.py: modo --control pasa sobre la ISO auténtica; modo candidato sobre la misma ISO original falla correctamente por ausencia del SCRIPTPACK RC11O. Comprueba hashes de los dos archivos de audio, límites ISO9660, hash exacto del SCRIPTPACK RC11O, rechazo de START original JP y preimagen del getter de audio sin bypass. Es una puerta parcial, no un certificado de todos los recursos RC12P. Aún no conectada al parcheador ni probada sobre la candidata acumulativa final.

Siguiente integración: recuperar delta RC11T/RC11G o reconstruir la cadena fijada con las entradas JP requeridas, mantener RC11O + RC11T + RC12F y nombres RC12P; conservar ambos archivos de sonido originales y getter nativo; verificar narrativa española, voces, menús, capítulos, fuentes y DLC en PPSSPP. No promover a rama aprobada.

release_allowed=false
