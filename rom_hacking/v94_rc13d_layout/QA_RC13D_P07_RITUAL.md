# RC13D-P07 — Continuación QA del ritual (2026-12-11)

ISO íntegra P07 verificada nuevamente: 3f0615a28386c9294805eec78f4bf6fb0c9884f6a0aad4057c35a79283c1955e. PPSSPP 1.20.4, OpenGL software, sonido habilitado, salida SDL ALSA con FIFO PCM regulada (176400 bytes/s); sin mute ni backend dummy. Instalados en PSP/GAME/ULJS00183 los 18 EDAT y PARAM.PBP; los 19 hashes coinciden con la copia P07 reconstruida. No se ha demostrado activación de personajes o escenarios DLC.

## Resultados nuevos
- Partida nueva, prólogo completo hasta el último bloque, transición a la aldea y escena 3D del ritual.
- Adell: inicio del diálogo observado parcialmente. Mamá: tres páginas completas, de 2, 2 y 3 filas; no se detectó texto residual ni superposición fuera de caja en esas páginas. No se reprodujo la incidencia original del hospital al combate, por lo que «paliza! ♥» continúa abierta.
- Guardados de emulador en ranuras 1 y 2. Se avanzó a la siguiente página y se cargó ranura 2: PPSSPP confirmó State loaded y restauró la misma página de tres filas del ritual. No es prueba de guardado nativo PSP.
- Nuevo hallazgo: rótulo de aldea ホルルト村 permanece en japonés. Pendiente determinar si es texto nativo o gráfico; no modificar hasta identificar recurso.
- Captura sonora: 99113984 bytes PCM; 49556992 valores int16, 44621917 no nulos, pico 12973, RMS 1537.89. No se certifican categorías de sonido por separado.
- Cero coincidencias en log de bad memory access, bad execution, outside ISO, stopping emulation, atrac_no_data, unknown_format, failed to allocate y out of memory durante esta sesión.

## Continuidad
Puntos de control privados exactos de esta ISO, no publicados como binarios: ranura 1 ULJS00183_1.02_0.ppst (10947325 bytes, SHA256 9e670875db2bafbee5ade2f39aa8510d9a1963ff9b59680646bde4d0fe25836a); ranura 2 ULJS00183_1.02_1.ppst (10775023 bytes, SHA256 9e148f6d0b3006c94e648e67dd12cc3035cbce8dd6a9c7ea2299ec063c531537). Último punto comprobado: Mamá enumera dragón carbonizado, aceite de hada, espada Shura y huesos de dragón demoníaco. Ruta privada de sesión: /tmp/p07_qa_continued/cfg/ppsspp/PSP/PPSSPP_STATE. Emulador detenido al terminar.
Evidencias locales: RC13D_P07_QA_Continuacion.zip, 7049966 bytes, SHA256 5767e29f563134d24405a0d24514625c9d8e8e1d0bc4efaae41e69b008c4e88a. Capturas, configuración, log y auditoría; sin ISO, EDAT, PCM ni estados.
Pendiente: control libre de Adell, ficha NPC, enciclopedia, hospital y combate, cuatro etiquetas P07 en contexto, activación DLC, sonido individual, guardado PSP y Windows. No se modificó el juego ni se compiló nuevo parcheador.
runtime_certified=false; release_allowed=false.
