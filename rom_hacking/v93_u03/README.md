# V93-U03 — Diagnóstico narrativo, FontB y compresión experimental

No es una candidata final. No sustituye a U01 ni a S02.

## Resultado real
- Se reconstruyeron los 20 bloques N01 y sus 100 registros físicos: SCRIPTPACK y seis START decodificados coinciden con los siete SHA-256 de NARRATIVE_QA.json. Se preservan los demás registros.
- Se añadió el evento 101 V92-P05 (35 grupos, 42 páginas, 66 líneas JP, 22 turnos), con fuente S02 exacta. El registro resultante coincide con el hash histórico. Se comprobaron reversión y fusión con el pack N01.
- Se reprodujeron los 42 glifos FontB y 18 EDAT parciales; los tres miembros FontB son idénticos a los objetivos ANM07. No se aplicaron los otros cambios gráficos ni las 3.807 entradas de sistema.
- La ISO reubicada se reconstruyó en dos ejecuciones con hash idéntico. El compresor nuevo reduce el START parcial de 5014485 a 4936676 bytes, manteniendo el contenido descomprimido y 543219 referencias no solapadas. Permite mantener LBA 248176/249824 y tamaño original. Se verificó la reversión exacta de la variante in-place inicial y el mismo hash de una segunda copia.
- PPSSPP 1.20.4: la candidata reubicada abrió el título y carga; los rótulos se observaron deformados y al iniciar partida se quedó en Now Loading, con 99 líneas Bad memory access. El original llegó al prólogo sin dichos errores. Las resoluciones de prueba fueron distintas; no se atribuye la causa a la reubicación ni se certifica la variante in-place (sin ejecutar en PPSSPP).

[Resultados y hashes](PARTIAL_QA.json).

## Reproducción experimental
```sh
python -m pip install numpy
python rom_hacking/v93_u03/rebuild_partial.py original.iso DLC_JP salida_parcial
g++ -O3 -std=c++17 rom_hacking/v93_u03/compress_opt.cpp -o compress_opt
```
El CLI nuevo reutiliza los deltas y las funciones publicadas; su ejecución íntegra desde clon permanece pendiente por DNS. En local se ejecutaron funciones equivalentes sobre datos compactos y se contrastaron hashes completos. El compresor publicado coincide exactamente con el fuente local ejecutado (Git blob 09a91da55ca63a7f998594a3faa04f81c2248712). El paquete entregado aparte incluye los scripts locales portables y las pruebas, no ISO ni EDAT.

## Pendientes
Primero aislar la regresión mediante controles original, solo FontB, solo START narrativo, solo SCRIPTPACK, combinación reubicada y combinación in-place. No usar la compresión optimizada como predeterminada antes de certificar el motor. Después compilar N01 completo y U01 con deltas ANM y DLC originales; conservar el evento 101 solo si el registro de origen sigue idéntico. Recuperación histórica restante, desbordamientos, entradas adicionales, atlas y beta integral siguen abiertos. El maestro y los aplicadores S02/U01 no se modifican.
