# A09K — reparación de alineación nativa (candidata experimental)

## Hallazgo reproducible
A09J conservaba los bytes de las texturas, pero su reinserción narrativa modificó la longitud de talk00.dat dentro de START_JP.LZS de 220144 a 220113 bytes. Los 15 miembros siguientes quedaron desplazados 31 bytes (desalineación 1 modulo 16). En JP original y A09I, los 21 miembros del archivo comienzan en límites de 16 bytes. Los recursos afectados incluyen FontB.fnt/ftd, FontB0000/0001.txp, sys2.txp y face.dat. Los EDAT A09J presentan el mismo desplazamiento de talk00.dat: 396752 a 396721 en las cinco variantes, dejando 15 recursos desalineados por variante.

Simulación de lectura de CLUT desde el límite inferior de 16 bytes: primera entrada FontB A09J RGBA [0,255,255,255] (cian opaco), frente a la entrada intencional [255,255,255,0] (transparente). Coincide con los rectángulos cian y la alteración de transparencia denunciados. A09K recupera exactamente el offset A09I 0x8870a0 para FontB0000.txp y 0x8a74b0 para FontB0001.txp, restableciendo CLUT alineada y entrada transparente. El diagnóstico de paleta es inferencia explícita de una lectura alineada; aún no es una traza del GE capturada en Android.

## Reparación
Añadir exclusivamente 31 bytes NUL de relleno después del último registro ya terminado, después de los 57 ceros de cola existentes. Reconstruir a partir de los contenedores previos A09I/A09G conservando las posiciones exactas de TODOS los miembros, y conservar el texto A09J. Recompresión LZS, lectura de retorno y comparación de todos los miembros. ISO: solo START_JP.LZS y su longitud ISO9660 cambian respecto de A09J. Preservados EBOOT, corrección previa de transición GE, SCRIPTPACK, 249 registros corregidos, logos, PMF y recursos manuales. DLC: solo START dentro de cada EDAT cambia; se conserva el único diálogo modificado en A09J. Todos los miembros internos salvo el relleno de talk00 idénticos. ZIP probado por CRC y SHA de 18 miembros/5 variantes. PARAM.PBP no está en el ZIP de fuente; el usuario conserva el suyo.

Invariante de futuras integraciones: no concatenar talk00 de longitud arbitraria a los recursos gráficos. Mantener posiciones físicas previas cuando quepa; en caso contrario compensar con relleno nativo y comprobar cada offset modulo 16, CLUT, límites y tamaños antes de producir parches. No interpretar edición estática de texturas como validación de sus direcciones.

## Pruebas
PPSSPP 1.20.4 Linux offscreen OpenGL, arranque limpio sin estado previo, escala 1x y salto de frames para acelerar. Se observó el logotipo A09J en MOV00, título y menú continuado, nueva partida, transición negra/cargando, primeros subtítulos del prólogo con contraste normal y rótulo Aldea de Holt. Sin cian opaco en los textos observados. La prueba terminó a los 180 segundos en esa escena. No se certifican parpadeos temporales al usar FrameSkip=4 ni el HUD del pueblo, las secuencias específicas del usuario o el dispositivo Android. Las pruebas anteriores A09I de GE se conservan, pero no se extrapolan a todo el juego.

## Artefactos acumulativos privados
ISO JP SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55
ISO A09J SHA-256 3c90ff895835ac75c547f3299f63b3ef3a0589483d51aca7450a4feb005f3193
ISO A09K SHA-256 a0e17dea2ae0847bd9390469b00b46e9668fa365425bd59cab9058b6e7edfcdd
Xdelta A09K SHA-256 25526034a37a35bcb97977e417b064f14b7093e5a3b228f3609d02fa927b22ae (88636893 bytes), reconstrucción byte a byte desde JP verificada.
DLC A09K ZIP SHA-256 5b6c43abf5fc09d5dbddb53e69502d8bfb21dc779bf3e210bcaacf923f59f6fe (68230485 bytes).
Ambos archivos privados guardados en Biblioteca; no se publican ROM, EDAT ni arte comercial en GitHub.

Reproducción local: recuperar y verificar ISO JP, parches A09I y A09J y ZIP DLC A09G/A09J aportados, montar ambos ISO; copiar fix_narrative.py de a09j junto con scripts de esta carpeta y recuperar inspect_iso.py, native_b.py y vcdiff.py de los checkpoints precedentes conforme a imports. Ejecutar repair_alignment.py, repair_dlc_alignment.py, audit_palette.py y compose_delta_j.py. Consultar QA_ALIGNMENT, QA_DLC_ALIGNMENT, QA_PALETTE y QA_DELTA. No distribución definitiva: no hay EXE Windows validado.
