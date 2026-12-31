# A09AY — alineación numérica localizada

Candidata experimental acumulativa sobre A09AX y la ISO japonesa original ULJS00183. Solicitud del 31-12-2026: únicamente los números del detalle de senadores y de la columna NV de la lista de personajes.

## Cambios

- Asamblea Oscura: el marco original tiene x=320..476. Se conservan rótulos, textos, alto/ancho y posiciones; se redirigen solo las llamadas 08937ff0, 08938030 y 08938070 a una variante local de la pareja etiqueta/valor. El fallo era usar la métrica proporcional de texto para números dibujados con paso de 15 px. Se conserva anclaje derecho x=468 y el renderizado grande para Nivel (hasta 9999). Los contadores son de 16 bits sin signo: Participaciones a partir de 100 y Enem. derrot. a partir de 1000 emplean los dígitos compactos nativos de 8 px (sin truncar). Las métricas reales muestran que Participaciones termina en x426 y Enem. derrot. en x416; para 65535 el valor ocupa x428..468.
- Lista de personajes: la función compartida 08907c60 tiene dos llamadores. Únicamente para el retorno 089520cc se sustituye la alineación izquierda por la rutina nativa derecha; unidades x199..207, siguiente columna PV x211. Los niveles de cuatro dígitos comienzan x175 y los de dos x191. Se preserva la otra llamada, 0894a91c.
- Único miembro ISO modificado: EBOOT.BIN, cuatro instrucciones de llamada, ampliación de un PT_LOAD en padding verificado y 368 bytes de código. No se cambian datos de traducción, gráficos, vídeos, audio, DLC, nombres, diálogos ni renderizadores compartidos. La reparación de PMF de A09AX se conserva byte por byte.

## QA

- Reconstrucción íntegra del VCDIFF sobre JP, comparada byte por byte con A09AY. Conservación íntegra de A09AX fuera de los seis intervalos documentados.
- PPSSPP 1.20.4: 33 casos ejecutados por MIPS real, con intercepción únicamente de envío de glifos/cuadriláteros. Comprobación de cada dígito, coordenadas x1/x2 y no regresión del segundo llamador.
- Repetición con métricas reales de la fuente observadas en el savestate del usuario; 33 casos, 320 envíos. Se comprobaron los límites de los tres rótulos y todos los valores, incluidas transiciones 99/100 y 999/1000. La primera revisión detectó solapamiento en Participaciones con tres cifras; la versión final lo evita. Ninguna métrica privada o imagen de juego se publica.
- Estas pruebas nativas no son capturas visuales del menú con una partida normal; la validación visual en Android queda pendiente.

## Reproducción

Colocar los archivos de este directorio en `work/a09ay`, los módulos auxiliares de `rom_hacking/a09ax_native_pmf/helpers` en `work`, y los archivos privados JP.iso y A09AX.iso más el xdelta anterior (A09AX) bajo `work/out` según manifiesto. Ejecutar `python a09ay/build_a09ay.py`. Para la prueba instrumentada se requiere la instalación PPSSPP 1.20.4 y el controlador de QA de versiones anteriores bajo `work/runtime`. `test_native_metrics.py` necesita el savestate privado del usuario en `upload`; no usa recursos externos. `smoke_boot.py` arranca la ISO final sin instrumentación MIPS.

El delta acumulativo se entrega privadamente. No se publican ISO ni material comercial extraído.
