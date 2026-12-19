# RC13D / P21 / A09F — auditoría preventiva acumulativa (experimental)
Fecha de cierre: 19/12/2026. A09F conserva A09E y todos sus avances anteriores; el xdelta se aplica directamente a la ISO JP original autenticada, no a A09E.

## Fallos localizados y cambios
- 14 cabeceras centradas por la medición monoespaciada original: Bolsa, Almacén, Bolsa de sobornos y Pronóstico del Sol Oscuro. Redirigidas a la medida proporcional. Las dos últimas podían desbordar el marco.
- Las 431 líneas de charhelp (163 registros, hasta tres líneas) se midieron con las métricas del ejecutable. 98 excedían los 330 px del cuadro anterior. Panel principal 346→442 px; margen útil 426 px. Tres líneas del cuadro principal y dos líneas auxiliares en cuadros de 346 px reciben ajuste selectivo.
- 608 objetos: 132 nombres superan los 120 px de ancho disponible en las listas estrechas verificadas (siete llamadores). 91 descripciones superan los 426 px disponibles de la barra de ayuda. Cuatro dibujantes de barras de 442 px reciben ajuste selectivo.
- 372 técnicas: 109 nombres superan el presupuesto de 120 px antes de la barra/indicador en la lista identificada; 97 descripciones superan los 426 px de la barra inferior. Se protege la lista y la barra compartida.
- 125 nombres de especialistas: 6 superan 145 px de presupuesto conservador para reservar seis cifras y margen. Se protegen las dos rutas de nombre del panel con contador independiente.
- 14 referencias antiguas en ISO: 12 LV→NV y dos COUNTER→CONTRA. 18 EDAT: siete LV→NV por EDAT, preservando START_JP propio de las cinco variantes. El actualizador DLC es acumulativo para entradas A09D o A09E autenticadas.
- No se abrevia ni modifica una cadena por su longitud. Solo se reduce la escala horizontal cuando el avance proporcional excede su presupuesto; no se cambia escala vertical ni fuente, textura, paleta o recurso manual. Algunos nombres muy largos podrían resultar estrechos; necesitan prueba visual de legibilidad.
- Tabla exacta de 993 anchos de marcadores (0..198, 283..1076), empaquetados a 10 bits; sin añadir lectura de disco en esos casos. Se conserva íntegro el helper de mapas A08U. Para marcadores ajenos a esos rangos se conserva la medición nativa; no se atribuye cobertura exacta del banco completo.

## Auditoría estática reproducible
- 47 archivos ISO inventariados y comparados; 1165 miembros de contenedores, 615 LZS descomprimidos sin fallo.
- 236 TXP inventariadas; escaneo independiente de 3486 planos de animación/1046 grupos comparados con JP sin candidatos de duplicados parcialmente localizados según igualdad exacta de geometría y paleta. Esto no es reconocimiento visual de todos los textos de imágenes.
- 1954 referencias al banco de texto resueltas, ninguna inválida; 18 tablas de diálogo con 16136 entradas estructurales revisadas.
- Cero coincidencias de HP/SP/HIT/SPD/ATK/LV/COUNTER en campos textuales estructurados y corridas codificadas examinadas; cero patrones obsoletos de tutorial buscados. No implica corrección lingüística de cada frase ni ausencia de otros anglicismos.
- Barrido conservador de 271 llamadas de menú con posición y marco identificables: cero candidatos de desbordamiento en esa muestra; no equivale a inspección de todas las llamadas dinámicas.
- 14000 escenarios ejecutados en un intérprete de las instrucciones MIPS reales del helper con funciones nativas de medida/dibujo simuladas: resultado, presupuesto, argumentos, RA, SP y escala vertical verificados. 28 instrucciones de llamadores modificadas.
- Aplicación/reconstrucción bit a bit desde JP y comparación exhaustiva con A09E fuera de los intervalos modificados; solo cambiaron EBOOT.BIN, START_JP.LZS y START_VM_JP.LZS. Ningún recurso gráfico nuevo.
- PPSSPP 1.20.4 registra arranque de A09F. En esta sesión no se consiguió captura visual de las pantallas afectadas. No se afirma prueba real de cada menú, batalla o DLC.

## Pendientes, sin modificaciones especulativas
- Anchos de nombres/clases de personajes: 16/9 candidatos en char.dat interno, 8/4 en CHAR.DAT externo; requieren determinar ancho de sus llamadores, no se declaran desbordamientos comprobados. 14 marcadores de banco fuera de rangos de tabla tienen ancho >426 px (algunos en WISH/WISH2/zukan); verificar escenarios y alineación antes de tocar.
- Mapas y áreas usan el ajuste introducido en A08U; las cadenas que exceden 213 px están registradas, no se vuelven a modificar.
- Verificar visualmente carteles Geo, premios, paneles de inventario/estado, rareza, DAÑO/TOTAL, barra de ayuda, técnicas, Asamblea, especialistas, equipamiento y nombres largos, tanto PSP como PPSSPP Android. Diferentes escalas de pantalla no sustituyen una prueba a 480×272.
- El título japonés gráfico pendiente previo de A09D no se cambia en A09F. No se crean imágenes IA.

## Reconstrucción y comprobaciones
Desde esta carpeta, con A09E, su xdelta y JP auténticos, Python 3:
    PYTHONPATH=../a09e python edits_f.py A09E.iso
    python test_fit.py eboot_f.elf
    python build_f.py A09E.xdelta JP.iso A09E.iso A09F.xdelta A09F.iso
    PYTHONPATH=../a09e python audit_all.py A09F.iso JP.iso A09E.iso

Para la auditoría de planos se requiere native_b.py original con atlas de A09D y sus dependencias; ejecutar audit_duplicates.py con JP.iso y A09F.iso, utilizando el PYTHONPATH de A09D. El informe registra coordenadas/IDs y hashes, sin archivos comerciales ni recursos extraídos.
- SHA256 JP: afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55
- SHA256 xdelta A09F: 0eedcd308d4e6b6d4fa8958fea573ad90b0b5f1494b18837446ba1741f42466d (87 039 728 bytes)
- SHA256 ISO A09F: 1008547269a1b3892bf4dcf1090c74c430ab105eb9caa3c60b48741e0d9ed46f (862 797 824 bytes)
- SHA256 ZIP actualizador DLC A09F: c6d6c95774e21011a95bd80352d76724cd3927485330e13218e6d4a91f7fd582
- Rama acumulativa base-canonica-acumulativa-rc12f; pendiente aceptación y comprobación visual para versión definitiva.
