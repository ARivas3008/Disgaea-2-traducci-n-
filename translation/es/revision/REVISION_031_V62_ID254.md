# V62 — Rastreo del ID gráfico especial 254

La coincidencia literal de 0x4E con ID interno ANM sigue siendo 489/500 (97,8%). Los 11 registros comparten 254, ausente de los 1596 bloques ANM. No se altera denominador ni se inventa asociación.

## Avance verificable
Se extrajo el AppImage PPSSPP 1.20.4 suministrado; el primer intento falló por PulseAudio. Se configuró SDL_AUDIODRIVER=dummy en copia extraída, Xvfb y OpenGL, y DumpFileTypes=7 en [General] mediante --appendconfig. Log confirma arranque de d2_audit.iso. El volcado ULJS00183_EBOOT.BIN es ELF32 MIPS LE, 1611136 bytes, entrada 0x08804000, SHA256 630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77. No se distribuye el volcado ni se altera ISO. Referencia: https://www.ppsspp.org/docs/development/developer-tools/

## Ruta MIPS candidata
Se inspeccionó .text (offset 0x54, VA 0x08804000, tamaño 0x160a98): 17 instrucciones inmediatas 254 de las familias ALU examinadas. 0x0886F0EC carga a1=254; 0x0886F0F0 llama 0x08895F44. A 0x0889AA5C se lee a1 desde +0x4E y a 0x0889AA60 se llama la misma función. Esta llama 0x0883C2E0, que transmite índice a 0x08835F90 con banco 0. 0x08835FF4–0x08836034: tabla de remapeo opcional por banco, índice byte, comprobación de rango con fallback a 0. 0x0883617C–0x088361A8: acceso a tabla de punteros. No certifica que los once registros usen este camino ni su representación gráfica. Pendiente tabla efectiva en RAM y trazas de instancias.

## Mapas
208 archivos .chr y 2553 registros, cabecera 16 bytes, contador LE16 a +2, stride 192 y cola 16: tamaños exactos en 208/208. Primer LE16 de cada registro <500, compatible con índice char pero no certificado semánticamente. Cero coincidencias de ese campo con los once índices excepcionales. Pueden generarse por scripts u otra tabla; no inferir ausencia de objetos.

## Entrega y límites
ZIP local Disgaea2_V62_rastreo_ID254.zip con manifiesto .chr, desensamblado parcial, QA y extracto log. Integridad verificada. Sin binarios originales. Arranque PPSSPP no equivale a prueba visual de los 11 objetos. Coincidencia directa 489/500; resolución alternativa todavía no confirmada.
