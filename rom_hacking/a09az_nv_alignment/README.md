# A09AZ — alineación de las columnas NV

Base A09AY acumulativa. El usuario exige que la última cifra coincida con la V del encabezado NV, sin desplazar el encabezado; acepta posibles superposiciones con nombres largos. No se cambian nombres, textos, fuente, tamaño, ni gráficos.

Se auditaron las seis llamadas reconocibles que dibujan el rótulo NV desde el atlas con UV 36,28: cuatro encabezados de listas y dos indicadores individuales. Las cuatro listas se alinean mediante la rutina nativa derecha de 8 px por dígito; las dos tarjetas individuales y las llamadas de PV quedan intactas. Encabezados x175..191 y x339..355 (dos llamadores de 08907c60), senadores x277..291 (los tres modos de ordenación) y selector de cuatro filas x+156..170. Se emplean anclajes x183,347,283 y x+162 respectivamente. El borde derecho del último dígito coincide con el extremo derecho del encabezado. No se reubican ni comprimen nombres, por decisión explícita del usuario.

Solo se modifican 40 bytes del wrapper previo y cuatro llamadas de EBOOT. Se mantiene el detalle numérico de senadores de A09AY, todos los vídeos reparados de A09AX, las traducciones y los 18 DLC sin cambios.

QA: 71 casos con PPSSPP 1.20.4, ejecución MIPS real y captura de coordenadas de envío de glifos (420 envíos). Se validaron dígitos, anclajes, contadores máximos y las tres filas del cuadro derecho anterior con métricas de fuente reales. Se reconstruyó la totalidad de la ISO desde el VCDIFF sobre JP y se comprobó que no cambia ningún byte fuera de los cinco intervalos registrados. Pendiente comprobación visual con partida normal en Android. No se publica ninguna ISO, savestate, vídeo o recurso comercial extraído.

Reproducir: colocar esta carpeta bajo work/a09az y la carpeta anterior bajo work/a09ay. Utilizar los helpers anteriores bajo work, JP.iso, A09AY.iso y el xdelta A09AY bajo work/out. Ejecutar python a09az/build_a09az.py y python a09az/test_native.py con PPSSPP 1.20.4 y el controlador de QA previo. El ensayo de métricas requiere el archivo privado del usuario en upload.
