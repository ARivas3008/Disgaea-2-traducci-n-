# Recuperación y consolidación V93

Punto de entrada de los trabajos recuperados. No equivale a una versión final del juego.

## Fuentes y parches

| Trabajo | Ubicación | Estado |
|---|---|---|
| Evento 101, variante independiente P05 | [Archivos originales](../../rom_hacking/v92_p05_event101_layout/) | 4 blobs idénticos; conservado aparte de P05 acumulativo |
| Sistema S01 | [Aplicador y QA](../../rom_hacking/v93_s01/) | Histórico: regresión de menú documentada |
| Sistema S02 y FontB | [Aplicador y QA](../../rom_hacking/v93_s02/) | 3807 entradas tratadas, 42 glifos, seis START originales recompresos exactamente |
| Narrativa N01 | [Aplicador, deltas, plan, QA](../../rom_hacking/v93_n01/) | Recuperación exacta; reconstrucción repetida con originales |
| Narrativa histórica V92 | [Módulos históricos](../../rom_hacking/) | Planes y documentación conservados; varios deltas originales no recuperados |
| Gráficos ANM | [10 paquetes ZIP](../anm/paquetes/) | 89 entradas de archivo, tamaños y CRC indexados |
| Gráficos ANM03–07 + FontB | [Parche acumulativo](../anm/lote07/parche_ANM03_07_FontB_OMITIR_acumulado.json) | 58 rangos; aplicar solo al original |
| DLC03 gráficos acumulados | [Parche](../anm/lote07/parche_DLC03_ANM_acumulado.json) | 5 variantes; aplicar solo a los originales |
| Auditorías V91-P02 | [Manifiesto histórico](../../audits/MANIFIESTO_PENDIENTES_V91_P02.tsv) | 2 de 25 rutas exactas presentes; 5 TSV regenerables; 18 rutas restantes sin bytes exactos recuperados |

Se revisaron 15 ramas de trabajo previas: 14 estaban contenidas en main. La variante independiente P05 se preservó con los cuatro archivos exactos, sin sustituir P05 acumulativo.

## Verificar y extraer

```sh
python tools/recovery/verify_recovery.py
python tools/recovery/verify_recovery.py --extract trabajos_recuperados
```

El inventario fija SHA-1 Git y SHA-256 de los paquetes; la verificación también lee el contenido de cada ZIP. La extracción mantiene carpetas separadas por paquete y rechaza sobrescrituras diferentes. Los 10 ZIP ya estaban presentes y sus blobs se verificaron; no se duplican. El verificador es una herramienta nueva, todavía no certificada con una ejecución en un clon completo.

## Reconstrucción reproducible actualmente ejecutada

```sh
python -m pip install numpy
python rom_hacking/v93_n01/apply_narrative.py original.iso DLC_JP salida_n01
```

Se necesita g++ con C++17, ISO japonesa original ULJS00183 y 18 EDAT japoneses originales más PARAM.PBP. No usar Python -O. No distribuir ISO ni EDAT originales.

La reconstrucción N01 se repitió con éxito: 862781440 bytes, SHA-256 `78ef7dc01b1f14751529a38a6bd7ed98194da4d1f4d056030e105473011689db`, 18 EDAT, reversión exacta, 20 bloques nuevos / 100 registros físicos, uno bloqueado. El maestro no fue modificado.

## Recuperación pendiente y separación de capas

- Los originales de varios paquetes narrativos históricos C01–C05 y otros deltas no están disponibles. Conservar los planes existentes y no inventar sustitutos.
- 1086/1704 claves narrativas están documentadas individualmente, más 81 de C05 solo en agregado (1167 potenciales). Esto NO significa que las 1167 estén insertadas en N01.
- Cinco tablas históricas pueden regenerarse desde la ISO mediante `PYTHONPATH=tools python tools/anm/lote08/recuperar_historicos.py original.iso .`, con comprobación de los hashes originales antes de escribir.
- No superponer el parche gráfico a la ISO N01 por offsets: ambos afectan START. Para una futura candidata integral, aplicar cada familia al original, comparar miembros descomprimidos contra el mismo original, resolver conflictos explícitamente, recomprimir con S02, reconstruir SCRIPTPACK y cada EDAT independientemente, conservar miembros gráficos externos y validar en PPSSPP.
- Los tres paquetes locales V93 fueron comprobados con sus SHA256SUMS. Los informes de ejecución pequeños S01/S02 se recuperaron de ellos; QA detallada de sistema y capturas siguen en los ZIP locales, no en Git. Se conserva el manifiesto de sus hashes.
- Esta recuperación no certifica una ISO con gráficos, toda la narrativa y sistema simultáneamente ni el 100% de traducción.
