# V56 — Asociación estática de personajes, habilidades y animaciones

## Extracción directa de la ISO japonesa
Se descomprimieron y analizaron START_JP.LZS (21 entradas), START_VM_JP.LZS (30) y START_VM2_JP.LZS (1). La salida de START_VM2_JP.LZS es idéntica a START_VM2_JP.DAT. Se localizaron también los recursos comunes anm0000.dat, anm0001.dat, anm0002.dat, effect0.psp3d, humanaction.dat y monaction.dat. No se ha interpretado íntegramente su contenido.

- magic.dat: 372 registros de 112 bytes, cabecera de 8 bytes y relleno final de 8 bytes. ID LE16 a 0x00, nombre desde 0x0A. SHA256 ef16b5eaae6b4a9b73da2f24d349aacdf7b2b091dfc6623076a05beda342c96c.
- char.dat: 500 registros de 246 bytes, cabecera de 8 bytes; nombre y clase de 23 bytes cada uno. Campo identificador en 0x4C; campo de familia gráfica candidato en 0x4E; 32 slots LE16 a partir de 0x76 y 32 valores paralelos compatibles con niveles desde 0xB6. SHA256 ddaac2d49c254c26d699ebcacdd7f2305884bb63a38de7b55918e125f5066bf9.
- 2066 slots no vacíos, 2042 coinciden con ID único de magic.dat (98,84%); 312 habilidades distintas tienen referencias en char.dat. 24 slots apuntan a los IDs 5001, 5002 y 5003 (ocho cada uno), no presentes en magic.dat base. Registros afectados: 153–158, 285 y 324. No se presupone que sean DLC.
- 565 entradas de ANMPACK, SHORTANIMEPACK y CUTINPACK; 565/565 coinciden con el manifiesto V53 en nombre, offset ISO, tamaño y SHA256. 486 nombres distintos, 462 hashes distintos. 79 nombres repetidos: 77 idénticos y 2 distintos (anm0381.lzs y anm0382.lzs). Preservar paquete e índice.
- 484/500 registros de personaje (96,8%) tienen candidato por familia numérica: floor(campo_0x4E/10) = floor(numero_ANM/10). No certifica el recurso exacto elegido en ejecución ni pose.
- 68/372 registros de habilidad (18,28%) tienen candidato por hipótesis ID+7000. No hay confirmación del enlace ataque-animación completo; el resto puede utilizar efectos compartidos u otros mecanismos. No confundir coincidencia de número con traza del cargador.

## Ejemplos de slots y familias
| Personaje | Registro char | Campo 0x4E | IDs de habilidades en slots | Familia ANM candidata |
|---|---:|---:|---|---|
| Adell | 0 | 10 | 1011, 1012, 1013 | 0011/0012/0013 |
| Rozalin | 1 | 20 | 1021, 1022, 1023 | 0021/0022/0023 |
| Axel | 2 | 30 | 1031, 1032, 1033 | 0031/0032/0033 |
| Etna | 3 | 40 | 1041, 1042, 1043 | 0041/0042/0043 |
| Yukimaru | 4 | 50 | 1051, 1052, 1053 | 0051/0052/0053 |
| Laharl | 7 | 80 | 1081, 1082, 1083 | 0081/0082/0083 |
| Mao | 398 | 310 | 1291, 1292, 1293 | 0311/0312/0313 |

IDs de ejemplo cotejables con el listado comunitario japonés de 2009 (https://wikiwiki.jp/cwcheat/魔界戦記ディスガイア2%20PORTABLE/技・魔法リスト); no documenta la fórmula ANM.

## Entregables
ZIP local Disgaea2_V56_asociacion_animaciones.zip: anm_v56.py (ejecución: python anm_v56.py game.iso carpeta_salida), V56_RECURSOS_ANM.tsv (565), V56_PERSONAJES_ANM.tsv (500), V56_PERSONAJE_HABILIDAD.tsv (2066), V56_HABILIDADES_ANM.tsv (372), V56_ANM_DUPLICADOS.tsv (79), V56_START_INVENTARIO.tsv (52), V56_QA.json y README_V56.md. Integridad ZIP comprobada. No se incluyen recursos propietarios originales.

## Pendiente
Interpretación de opcodes de scripts, animación y efectos; relación de humanaction y monaction con poses; trazas de ejecución y comparación con PPSSPP; variantes DLC; identificación cultural de ataques. No se ha ejecutado PPSSPP en esta fase. No se han modificado ISO, guiones o catálogos de traducción. Esta fase no certifica porcentaje de ataques con secuencia audiovisual completa.