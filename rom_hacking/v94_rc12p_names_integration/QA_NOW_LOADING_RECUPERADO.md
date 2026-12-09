# RC12P — recuperación diagnóstica de Now Loading

Se revisaron releases/QA_V94_RC02_RUNTIME.json, rom_hacking/v94_rc11o/QA_CUMULATIVE_RUNTIME.json, rom_hacking/v94_rc11s_font/QA_PPSSPP_VISUAL_01.json y rom_hacking/v94_rc10i/QA_CUMULATIVE_RUNTIME.json. RC02 y RC11O identificaron problemas de reorganización interna de SCRIPTPACK; RC11S reprodujo Now Loading incluso en control JP incompleto. El antecedente de RC11T con audio omitido no registra la instrucción exacta. En esta prueba SCRIPTPACK y START siguen originales: no se atribuye el bloqueo actual a la narrativa.

## Reproducción aislada
Entrada: copia gráfica RC12P con 20 recursos, remapeo MIPS y prefijo auténtico de 717085268 bytes; SHA256 12ae8a4fd66f9d5b5c1b9d773b7023f711191c7f69830c697227a8685745cacc. No contiene narrativa RC11O/RC11T ni DLC. El archivo original completo debería medir 854360064 bytes. Solo en una copia privada diagnóstica, extender con ceros hasta ese tamaño (NO son datos originales), mantener inicialización y apertura normal de objetos de audio y sustituir el getter de disponibilidad de audio VA 0x089487f0 (offset ELF 0x144844, offset ISO 1394756). Preimagen de 12 bytes d308023c0800e0032e334280; reemplazo 0800e0032110000000000000 (jr ra; addu v0,zero,zero; nop). El lector original consulta la bandera en RAM 0x08d3332e; el cargador 0x08828040 devuelve éxito sin cargar recursos si la consulta devuelve cero. La variante que omitía dos llamadas de apertura provocó BADF y se descartó. No aplicar esta modificación al EXE de distribución, ni usar una ISO rellenada como entrada auténtica.

SHA256 de fixture ejecutado c8f638ebe615a728ad3b2edf088385e2f9db94ada8e1dc8888fd239afa07bee9. PPSSPP 1.20.4 Linux, Xvfb 960x544, OpenGL software, SDL dummy, sonido deshabilitado, entradas X11 Circle y Tab con ventana enfocada. No se afirma velocidad real ni ejecución estricta sin errores: log con 41 Bad memory access (ignorados), 4 ATRAC_NO_DATA y 2 UNKNOWN_FORMAT en el momento de la medición; 0 Stopping emulation. No certificar audio.

## Observaciones reales
PASS diagnóstica: menú, nueva partida, cuatro bloques del prólogo RC12F y transición al pueblo, primer diálogo Adell y cambio de interlocutor a Mamá. Adell a la derecha y Mamá a la izquierda completos, contorno visible, sin recorte ni invasión evidente de la caja en las capturas. El diálogo sigue en japonés (no es la candidata narrativa completa). Papá, Axel, nombres largos, otros 20 IDs y 17 carátulas en su contexto siguen pendientes; el FIN solo está verificado por hash. El bloqueo de arranque queda superado para esta fixture, no para una release.

Capturas entregadas en conversación, no publicadas como PNG en este commit:
- 01_menu.png ffccef6401e0faf07e457782f9fe3dbae37704c2569dafea0db12f6a26a0ec35
- 02_prologo_RC12F.png 7b0e65b1594f1df1bc4e0851e46591fbf655b90352dc14e112f6a5629146d1fc
- 03_vez.png 2cf16fed830b035bb696e99eb9b75bf17e2dbf93abc3d19dc9c46e66e828218d
- 04_Adell.png 3b4220ebe4f65474f2d3bb516b3e32d7bbfe3fcc21b33b8b470065551221c4e5
- 05_Mama.png 3f28960bba8792f2300f826273f31802807fdbf2af309c61c21b96ae7c8de419

release_allowed=false. Sin cambios en la rama canónica ni distribución de ISO. Recuperar ISO íntegra y deltas narrativos/fuente/DLC para repetir sin omitir audio.
