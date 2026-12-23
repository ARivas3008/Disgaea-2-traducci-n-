# A09X — Guardas de nombre y título de personajes
Base acumulativa A09W, 2026-12-23. Conserva parches anteriores y gráficos manuales.

## Diagnóstico
Los campos de personaje activo están en +0x3a8 (21 bytes de nombre) y +0x3bd (19 bytes de título). En los bancos char.dat de la ISO hay siete registros por banco con nombres de 21–22 bytes sin espacio de terminación, dos nombres distintos. Una copia sin límite puede mezclar campos o leer metadatos vecinos. A09U protegía tres rutas de títulos heredados, no los numerosos accesos restantes. A09W ya trata los senadores.

## Cambios
- 40 rutas de escritura y 23 de copia de lectura de campos, 10 llamadas directas de dibujo, 25 rutas de formato y 6 concatenaciones. Límites explícitos, terminador NUL, no cortar glifo multibyte, no modificar estadísticas vecinas.
- Recuperación de prefijos de títulos históricos con tabla A09U (53 entradas); dos nombres canónicos largos renderizados completos mediante los identificadores 1394 y 1747, preservando los IDs de versiones anteriores. No se cambian nombres manualmente elegidos fuera de este ámbito.
- Sustituye exclusivamente el signo de interrogación japonés de ancho completo por ASCII en los campos de nombre/título, sin revelar personajes bloqueados. DLC: 32 campos modificados en las cuatro variantes con placeholders; la quinta conserva bytes A09W. Se conservan cartelas y correcciones anteriores.
- El payload extiende el último segmento existente, no instala un nuevo segmento; sólo EBOOT.BIN cambia respecto de la ISO A09W.

## Validación
Reconstrucción JP -> A09X verificada independientemente con SHA256. 2.082 casos de instrucciones MIPS aprobados (incluye 1.792 campos de los bancos). Se interceptó la función final de dibujo/formato para comprobar texto y argumentos. 18 DLC verificados desde A09M exacta; preservación de demás miembros y tamaños, CRC del ZIP. No se certifica validación visual porque el intento de arranque de PPSSPP 1.20.4 no inicializó SDL/PulseAudio en esta sesión. El audio doble y otras traducciones/arte fuera de alcance siguen pendientes.

## Reconstrucción privada
Obtener del usuario la ISO japonesa original y XDelta A09W. Extraer char.dat privado de START_JP.LZS (probe.py). Ejecutar compose_a09x.py JP.iso A09W.xdelta A09X.xdelta. Para los DLC, obtener los ZIP privados A09M completo y A09W diferenciales en las rutas que usa fix_dlc_x.py, compilar exact_lzs.cpp y ejecutar el script. Dependencias comunes: probe.py, vcdiff.py, fit.py, fix_panels.py, native_b.py y make_recovery_v.py de revisiones anteriores; scripts nuevos y QA en este directorio. Los entregables privados se verificaron antes de guardarlos en la biblioteca; no se añaden ISO, EDAT ni assets del juego a este commit.
