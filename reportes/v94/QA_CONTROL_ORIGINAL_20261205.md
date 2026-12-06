# Control original — 5 de diciembre de 2026 (Lima)
## Ejecución nueva
PPSSPP 1.20.4 SDL Linux, Xvfb 960×544, OpenGL software, audio dummy. El AppImage imponía SDL_AUDIODRIVER=pulseaudio en .env y fallaba sin servidor; se cambió solo la copia extraída a dummy. ISO original intacta, 854360064 bytes, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. PARAM.SFO verificado directamente: ULJS00183, DISC_VERSION 1.02.
- Arranque, presentación, menú, apertura del gestor sin datos, retorno, partida nueva y texto del prólogo observados en ejecución real.
- No se probó la candidata española. No se ejecutó el hook MIPS.
- Configuración solicitada IgnoreBadMemAccess=False y EnableCheats=False, valores efectivos no comprobados. El log contiene únicamente mensajes BOOT; no demuestra cero accesos inválidos. Audio no evaluado.
## QA-008 actualizado
El ClientError ya no impide la ejecución local. Nuevo bloqueo: el archivo Disgaea2_V94_RC02_Parche.exe (11.406.848 bytes) está localizado en Biblioteca, pero la materialización de bytes fue denegada; también se denegó el ZIP RC01. Git local no resuelve github.com; el conector sí lee archivos de código, pero no hay releases ni artefactos Actions disponibles. Se requiere adjuntar directamente RC02 (SHA-256 esperado f2d5595ff6b6a24688782d0567a7042d8858100a79bd961b34f7772439eac27a) o su fuente/deltas verificables.
## Evidencia
Paquete local Disgaea2_QA_V94_control_original.zip entregado por el chat, contiene nueve capturas PNG originales, log, configuración solicitada y manifiesto. No se publican ISO ni datos originales comerciales. Las capturas no se han copiado a GitHub; se fijan los hashes:
- 09_menu.png: ffccef6401e0faf07e457782f9fe3dbae37704c2569dafea0db12f6a26a0ec35
- 06_original.png: c7eb81bfd1363dfe0f4700e71e2c88296a17e278ff621de6c1d11a2a7a04dca6
- 13_dialogo.png: c646b2ad0c6a668d45ffa73ec2dafb210cdd83a2fae4fe230cf4c8d297a73225
- 14_prologo_avance.png: a44727961d2a5c6e7d6e3acae96bd8ad604ac4470b81729c5cda914095192599
## Pendiente
RC02/RC03 acumulativa, ritual completo, primera batalla, 426 registros históricos, glifos, paginación, Axel, DLC, guardado y carga con datos, Windows. Sin nueva release ni modificaciones de main. No se incrementa la cobertura del betatesting español.
