# RC12F — prueba real parcial de parche y arranque PPSSPP

- ISO japonesa íntegra recuperada en esta sesión: 854360064 bytes, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.
- Recurso FIN, anm8448.dat/block5/plane0: XOR zlib extraído del manifiesto canónico, 8192 bytes, 2178 bytes no nulos, offset 591402480.
- SHA-256 origen verificado: 2f9298e048eaaa77930ef2c3ec7cc032bb6ebbfb2abe6b760ece7ff1f2b2b7d6.
- SHA-256 destino calculado y coincidente: 7c5d02fd645fc5e3305ce7e37be24bae0f0b8c2b2bbfda2b31b7aa96bc91d6d0.
- Copia diagnóstica exclusivamente FIN: SHA-256 50942f70c344a9e73f4c25b54298c4777bb42344aaccda4007e8605fab56d090. ISO original no modificada. No se distribuye ninguna ISO.
- PPSSPP v1.20.4 extraído del AppImage aportado, Xvfb 960x544, OpenGL por software. Primer intento abortado por ausencia de PulseAudio; segundo intento con SDL_AUDIODRIVER=dummy en copia local de .env (no modificación del juego ni bypass de inicialización de sonido en ELF).
- Registro observado: "Core/System.cpp:634 N[BOOT]: PPSSPP v1.20.4"; "UI/EmuScreen.cpp:391 Booted /tmp/rc12f_qa/FIN_only.iso...".
- Captura real: NIPPON ICHI SOFTWARE PRESENTS. SHA-256 PNG da27116474ba597427f6276f8a591d26b184cc117bea8b36589bb0bd83958a4b. Segunda captura misma pantalla, proceso seguía activo. No se alcanzó FIN ni se certificó el menú principal.
- PASS: aplicación binaria del delta FIN y arranque hasta presentación de compañía. INCONCLUSO: progreso posterior y visualización FIN. BLOCKED: ejecución de acumulativo completo (assets narrativos ausentes, git ls-remote falla por DNS). No se probaron en ejecución el prólogo RC12F, las 17 carátulas, la tipografía RC11T ni DLC.
- Capturas conservadas como artefactos locales de conversación, no subidas a GitHub en este commit. release_allowed=false.
