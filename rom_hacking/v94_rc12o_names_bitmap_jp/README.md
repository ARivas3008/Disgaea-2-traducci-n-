# RC12O — nombres bitmap JP (desarrollo)

Entrada exacta aportada por el usuario JP_glifos_1a1.webp (256×64, A–Z a–z 0–9 en celdas 16×16) SHA256 93fe5d30ccd6afe4b3ab7ca12275f47b9006350aa18d1bdd18690a478dc2442d. EN_glifos_1a1.webp contiene alfabeto estrecho; JP conserva proporciones más anchas. Las dos imágenes son máscaras blancas con cobertura alpha, no contienen el contorno negro original de name.txp. Se usa JP para 21 rótulos alfabéticos (20 textos distintos); ???? conserva los píxeles EN. Se aplican las tildes á/ó manualmente, se cuantiza cobertura en paleta EN y se aproximan los contornos por vecindarios de píxeles originales. Sin remuestreo ni fuentes externas. Se reconstruyen también nombres propios para uniformidad. Atlas 256×256, 155 filas ocupadas, 32848 bytes; los dos ID de Zenon comparten UV, no cambia su identidad. El contorno no es exacto; revisar visualmente.

## Implementación
ELF original recuperado por PPSSPP: hash 630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77. La referencia a name.txp y sus dos rutas de dibujo de celdas fijas se localizaron en 0x0888fe9c–0x0888ff88. Sustitución in situ de 236 bytes, tabla de 22 rectángulos, uso de función de dibujo original 0x088333d8, posiciones originales (88,176,304,392), centro ajustado horizontalmente mediante max/min Allegrex (0x2c/0x2d), altura de dibujo igual a altura UV. Ningún escalado. Guardas de ID 1–22. Se preservan prólogo, FIN, carátulas y otros recursos en este experimento de nombres; no se ha reconstruido ni probado el acumulativo. Posibles solapamientos con retrato/caja requieren QA real.

Simulador de instrucciones local comprobó 88/88 combinaciones válidas de ID/posición y cuatro IDs inválidos (0,23,65535,0xffffffff). No equivale a ejecutar la rutina gráfica real. Se aplicaron ELF y TXP a copia del prefijo original de 717085268 bytes; hashes de todos los rangos externos a EBOOT y name.txp idénticos. El generador local reprodujo TXP byte a byte, el patch_elf local reprodujo ELF de destino. La variante publicada del generador es equivalente con la primera pasada de empaquetado redundante eliminada y guardas hash; no se ejecutó de nuevo desde GitHub.

## PPSSPP 1.20.4
Registro real:
- Core/System.cpp:634 N[BOOT]: PPSSPP v1.20.4
- UI/EmuScreen.cpp:391 Booted /tmp/rc12m_integration/rc12o_diagnostic_prefix.iso...
- ISOFileSystem.cpp:252 File '/PSP_GAME/USRDIR/SOUND_01_JP.DAT' starts or ends outside ISO. firstDataSector: 319696 len: 199557121
- ISOFileSystem.cpp:252 File '/PSP_GAME/USRDIR/SOUND_02_JP.DAT' starts or ends outside ISO. firstDataSector: 417152 len: 16385
- MemFault.cpp:330 Bad memory access detected! 0a00004c ... Stopping emulation.

El original truncado tuvo el mismo fallo previo de audio. No se omitió inicialización de audio en el código. No se llegó a diálogos; no se certifica visualización en juego. La ISO auténtica completa debe medir 854360064 bytes. Se conserva el original, no se rellena el prefijo ni distribuyen ISO/ELF. El instalador exige ISO íntegra de hash conocido, dump ELF original y TXP reconstruido. Para acumulativo, patch_elf verifica contextos; se requiere localizar name.txp dentro del TXPPACK reconstruido, evitar overlay provisional y comprobar compatibilidad con parche narrativo. No se han alterado archivos de la rama canónica; se mantiene candidata de desarrollo hasta QA y aprobación visual. release_allowed=false.
