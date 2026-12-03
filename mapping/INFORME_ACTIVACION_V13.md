# V13 — Condiciones de activación de eventos

Auditoría ejecutada sobre la ISO japonesa PSP facilitada. SCRIPTPACK.DAT: SHA256 9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812, NISPACK de 34 entradas. START_JP.LZS: SHA256 16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18; talk00.dat localizado en flujo descomprimido a 0x842F30, 282832 bytes.

## Resultados
18 archivos de diálogo, 16136 registros, 10740 con filtros locales, 5396 sin filtros locales, 613 indicadores distintos en listas, 3313 grupos con variantes (10127 registros). 603 registros tienen evento 0 y clave secundaria distinta de cero. Validación de conteos, offsets, relleno, intersección de listas y flags activos: sin anomalías. No se modificó la ISO.

Cruce con V12: 1584 bloques base (5101 intervenciones), 634 con filtro local y 950 sin filtro local. Las 18 huellas FNV1a32 por archivo de claves registro:evento:offset decimal coinciden. 120 bloques DLC (617 intervenciones) pendientes de contraste binario. Cobertura binaria por bloques: 92,96%, no equivale a resolución semántica de activación.

## Formato
Cabecera de dos uint32 iguales, luego N registros de 32 bytes. +0 offset relativo a 8+32*N; +4 evento; +8 clave secundaria; +12/+14 dos conteos uint16; +16 y +24 listas A/B de cuatro uint16 cada una. Polaridad candidata por pares de variantes: A activos y B inactivos. La conjunción y polaridad no se han confirmado en el intérprete. Se detectaron patrones de frontera 09/0A iniciales (1591 registros), finales (2015), 0C final candidato a llamada (7670); no constituyen desensamblado.

## Ejemplos
- 101, talk01_jp.dat 920/921: A=[] B=[101,199] frente a A=[101] B=[199]; inicio 09 65 00 en 920. Evento 102, 922, A=[101] B=[102,199], inicio 09 66 00. Correlación CMP02/CM100.
- 2002111, registros 314/315/316: B=[1611,1109], A=[1611] B=[1109], A=[1109]. El primer registro termina 09 4B 06 FF.
- Modo Axel, 1701–1703: flags 5001, 5002, 5003.
- 2602001/2602011/2602021, 2900001/2900002 y 2701001: no tienen filtro local; necesitan determinar el llamador externo.

## Reproducción
Ejecutar python tools/extraer_activacion_v13.py juego.iso salida [--v12 mapping/DISGAEA2_interlocutores_V12.tsv]. Genera tablas nativas y el cruce exacto de claves si se aporta V12. El paquete descargable entregado en el chat contiene también el inventario de variantes, catálogo de flags y huellas verificadas. No se han subido los binarios del juego ni las tablas completas generadas localmente al repositorio.

## Pendiente
Desensamblar intérprete y scripts, identificar origen y escritura de cada flag, confirmar disparadores externos y condiciones DLC, validar en PPSSPP. Los registros sin filtros no equivalen a activación incondicional. No se afirma 100% de identificación semántica integral.
