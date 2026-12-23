# A09W - corrección acumulativa experimental (2026-12-23)
Base A09V (conserva A09O–A09V); rama canónica acumulativa.

## Cambios
- Resultados del Mundo de los Objetos: dos paneles nativos ampliados a x=19..291; valores a la derecha por ancho proporcional, sin cambiar texto.
- Asamblea: se evita copiar nombres completos a un campo de 18 bytes cuyo atributo pisa el terminador. Marcadores seguros para los 64 senadores y búsqueda por índice también para partidas antiguas; se amplía el panel, se preserva la columna NV y sólo se ajustan horizontalmente los dos nombres excesivamente anchos. Panel de ordenación ampliado.
- DLC: las dos cartelas japonesas reportadas se traducen mediante cuatro comandos del recurso script00.dat, en las cinco variantes. 18 deltas acumulativos A09M→A09W recuperan también A09T.
- No se reemplazan las texturas manuales aprobadas.

## Reconstrucción privada
Los scripts son herramientas de modificación, no incluyen ISO, EDAT, ni recursos del juego. Requieren los archivos privados originales. Copiar las dependencias de las versiones previas si no están al lado (probe.py, vcdiff.py, fit.py, native_b.py, exact_lzs.cpp). Extraer senator.dat e InProgramTxtDB.dat de la A09V con las rutinas Virtual, nis, dec y start de probe.py. Ejecutar compose_a09w.py JP.iso A09V.xdelta A09W.xdelta. La herramienta make_recovery_v.py reconstruye un delta entre archivos XDELTA, no entre ISO. Para DLC, colocar A09M y A09T en las rutas privadas referidas por scan_dlc.py y compilar exact_lzs.cpp; ejecutar fix_dlc_cards.py.

## Validación y límites
- Reconstrucción completa JP→A09W, hash verificado independientemente; sólo cambia EBOOT.BIN respecto de A09V.
- Código MIPS ejecutado con Unicorn: 128 copias de senadores, 1749 casos de despacho de marcadores, 64 dibujos de senadores, seis casos de valor alineado. La rutina final gráfica se interceptó para comprobar los argumentos, sin afirmar validación visual integral.
- 18 deltas DLC decodificados, hashes verificados y CRC ZIP correcto.
- PPSSPP 1.20.4 arrancó la imagen y emitió fotogramas; registró fallo de reserva del hilo Ss PlayThread. Se ejecutó con sonido desactivado y no puede certificarse el audio.
- Pendientes: música doble en batalla, gráfico APROBADO, revisión visual integral y otras cartelas japonesas; la revisión global de espaciado y paginación no está cerrada.
