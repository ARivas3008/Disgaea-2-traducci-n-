# V92-C01 — Reinserción narrativa consolidada

Consolida P06, P06-B, P05-event101 y P07-A sin sumar de nuevo P03/P04 ni las 11 entradas de P05, ya incluidas en los lotes posteriores. La prueba real local extrajo SCRIPTPACK y START de la ISO original, regeneró las cuatro salidas independientes y verificó sus SHA-256 publicados. Se fusionaron los registros por nombre TALK e índice, sin solapamientos, y se reconstruyeron los índices y el NISPACK. Resultado: 1.942 registros modificados, 17 TALK, 12.206 otros registros y 17 recursos hermanos intactos. 155 textos simples + eventos 101 y 103 completos; evento 102 parcial (mensaje especial 0B intacto). 157/1704 bloques completos, uno parcial. No es la reinserción del maestro entero.

## Reproducción desde raíz del repositorio
Con originales locales de la revisión exacta y fuente V91 generada previamente:
```sh
python rom_hacking/v92_p06/reinsert_simple.py SCRIPTPACK.DAT START_JP.LZS P06.json --allow-experimental --output P06.DAT
python rom_hacking/v92_p06_b/reinsert_environment.py SCRIPTPACK.DAT START_JP.LZS P06B.json --allow-experimental --output P06B.DAT
python rom_hacking/v92_p05_event101/apply_event101.py SCRIPTPACK.DAT START_JP_V91_P01.dec EVENT101.DAT --allow-experimental
python rom_hacking/v92_p07_a/reinsert_scenes.py SCRIPTPACK.DAT START_JP.LZS P07A.json --allow-experimental --output P07A.DAT
python rom_hacking/v92_c01/consolidate.py SCRIPTPACK.DAT P06.DAT P06B.DAT EVENT101.DAT P07A.DAT SCRIPTPACK_C01.DAT --allow-experimental
```
El último paso no escribe nada si falla la revisión o un hash. El resultado local se comprobó además mediante un aplicador de deltas independiente, ejecutado de extremo a extremo contra la ISO original. El ZIP local de deltas se entregó al usuario, no se transfiere aquí; el código de consolidación del repositorio es una implementación equivalente aún no ejecutada como CLI. Ver QA.json para hashes exactos y límites.

No se modifica la ISO ni se integran fuente, tablas de sistema o DLC; SCRIPTPACK crece 39.263 bytes y requiere reconstrucción o reubicación en ISO. El modelo 272 px/tres filas y el avance por círculo no están certificados. No marcar P07–P10 completos ni confundir cobertura estática con pruebas de ejecución.
