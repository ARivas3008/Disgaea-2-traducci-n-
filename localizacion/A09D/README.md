# A09D — corrección acumulativa de Asamblea, gráficos y regresiones

**Aplicar sólo a la ISO japonesa original** ULJS00183, SHA-256 `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`. Base A09C: `41981dde729c8f6c3c2e54fcde8dd9fef74138b5a7addb61a9e356747f2aedf1`. No es un delta incremental sobre una ISO española. Archivo acumulativo: 87 031 527 bytes, SHA-256 `7808bff889221c3e89c0d01f0defab453d864707382d574aad48d3e2dc8d7da5`. ISO destino: 862 797 824 bytes, SHA-256 `716d1918cdbbfe3631b6a689c52f4314ea39ed59b36c78f7495bf1461e61a2c0`.

[Parche acumulativo (Library)](https://chatgpt.com/api/library/files/libfile_5751210d1ad48191807f36df94c1f245/download).

## Cambios
- DB569 cambia de «Probabilidad de aprobación» a «Aprobación» y 08932cc8 vuelve a usar la dirección íntegra de la cadena. Permanece la alineación del valor porcentual.
- DB458 Por PV, DB607 Enem. derrot., DB888 conserva Confirmar / Cancelar y los glifos nativos de círculo y cruz, separándolos mediante espacio ASCII. Marco 153→165 px y origen 308→296 px, borde derecho intacto. DB889 «Comprar y equipar», sin cortar palabras. Los textos de Almacén se mueven 4 px a la izquierda en ocho sitios y el control Al almacén también gana 4 px. Se conservan índices y delimitadores. 14 instrucciones, 5 registros.
- 51 planos visuales/texturas: cuatro copias internas o .dat de veredicto, dificultad y Asamblea, 46 copias idénticas de gráficos ya localizados (clapper en START, créditos de anm8608 y anm8429, presentadores/noticias en cuatro archivos) y number.txp. Se editan píxeles, no UV/animaciones/paletas. Tres variantes de presentador conservan sus paletas secundarias distintas; su primera CLUT y mapeo UV coinciden con el recurso español, variantes cromáticas no verificadas en escena. number.txp reutiliza letras del mismo atlas para NV, PV, PH, ATQ, PRE, VEL, SL, NVO, MANÁ, con edición manual del trazo de Q, del indicador pequeño NVO y de la tilde. Píxeles fuera de esos recortes intactos. No se generan imágenes mediante IA.
- De 3.486 planos ANM de tamaño >=64×32 (1.046 grupos por píxeles, CLUT0, UV y geometría originales), desaparecen los candidatos a duplicados japoneses exactos con una versión española inequívoca. No es un inventario OCR de todos los gráficos posibles. La revisión de 271 consumidores directos de texto con límites conservadores no reporta candidatos de desbordamiento, frente a 14 en A09C.
- 11 intervalos de ISO autorizados, resto idéntico a A09C. START y START_VM mantienen longitud comprimida y descriptor ISO exactos, descompresión cotejada. 337 entradas ANMPACK, exactamente 8 miembros .dat alterados. FontB, sys2, sys5, item, state2, WISH2 y charmake intactos. Se verifican 58 instrucciones finales acumuladas desde A09B, 47 de A08U intactas + seis supersedidas explícitamente por A09C, los cinco cambios A08P→A08Q y el bloque de 2.120 bytes del caché de 16 ranuras A08T byte a byte.

## Validación PPSSPP 1.20.4 Linux, ISO destino exacta
- MOV00: MPEG arranca 13:41.358, sale el hilo de audio 15:31.686 y sceMpegFinish 15:31.719, **110,361 s**. El menú Empezar/Continuar/Opciones aparece; canción subtitulada observada hasta el tramo final. Ninguno de los nueve PMF cambió respecto de A09C. No se modificó la reproducción ni se saltó la intro.
- Continuar desde **copia** de partida JP de nivel 385. Ordenar: criterio Por PV y cabecera NV/PV; PV 172497 completo, barra y columnas separadas. Asamblea Oscura: propuesta «Enemigos al máximo poder», maná 79649 y **Aprobación 87 %** sin solaparse; los costes mantienen su columna. La partida JP contiene nombres de personajes/objetos ya guardados en japonés, no se reescribió ni se guardó. Se verificó menú con Salir y Guía de lucha.
- Software rendering/FrameSkip=4, para QA visual; no equivale a medir 60 FPS en Android ni PSP físico. No se certifica cada combate, ventana o escena de la ISO. No se ha probado aún la dimensión visual de DAÑO TOTAL durante combate con esta salida; se conserva la corrección A09C sin reescribir el atlas aprobado. El título principal conserva logotipo JP, y se conservan firmas, textura decorativa y señales no transcritas inequívocamente (ver PENDIENTES.tsv). No indicar 100% visual hasta la comprobación de esas excepciones y de rutas restantes.

## Reproducción
Desde el directorio de trabajo del proyecto, con Python 3, numpy, Pillow y compilador C++:
```sh
g++ -O3 exact_lzs.cpp -o exact_lzs
python edits_d.py /ruta/A09C.iso
python build_d.py /ruta/A09C.xdelta /ruta/original_JP.iso /ruta/A09C.iso A09D.xdelta A09D.iso
python audit_menu.py A09D.iso
python audit_duplicates.py /ruta/original_JP.iso A09D.iso
```
audit_regression.py coteja archivos locales de la cadena previa siguiendo las rutas del workspace histórico (A08P/Q/T, fuentes A08U, A09B/C); no necesita distribuir ni modificar ISO comercial. Las pruebas de regresión y resultados se acompañan en qa_d.json y REGRESIONES.tsv. El archivo duplicate_audit_before.json es el mapa de duplicados confirmado por la revisión de los recortes, y se conserva como entrada de la edición. No incluye ISO ni ELF ni volcados de texturas completas.
