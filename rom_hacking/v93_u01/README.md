# V93-U01 — Integrador acumulativo experimental

Base: main f1f7bcecce542a03f8d68a15da113970f8f1e1fa. No es una candidata binaria certificada.

## Alcance
Combina la candidata exacta V93-N01 (S02, FontB y 20 bloques narrativos) con los 58 rangos ANM03–07 y las cinco variantes DLC03 (18 EDAT y PARAM.PBP). La narrativa histórica sin deltas recuperados permanece fuera.

- Verifica hashes Git de los tres manifiestos, ISO original, N01, rangos XOR y EDAT.
- Reconstruye el START gráfico histórico desde el original; verifica el SHA de la ISO histórica virtual sin distribuirla.
- Fusiona START por miembro descomprimido: cambios idénticos se deduplican, cambios independientes se conservan, cambios distintos en el mismo miembro bloquean la compilación.
- Reutiliza el compresor nativo S02 y exige recompresión original exacta, roundtrip y reversión por miembros.
- Conserva SCRIPTPACK de N01, los rangos gráficos externos y los miembros DLC ajenos a START del parche gráfico. PARAM.PBP adopta el delta gráfico verificado.
- Valida la reversión de la ISO con el original local. Solo publica la carpeta de salida cuando todas las comprobaciones terminan.

## Reproducción
Desde el clon, Python 3.11+, numpy, g++ C++17; ISO japonesa original y carpeta ULJS00183 original. No utilizar Python -O. No distribuir ROM, EDAT ni PBP.

```sh
python -m unittest discover -s rom_hacking/v93_u01 -p 'test_*.py' -v
python rom_hacking/v93_n01/apply_narrative.py original.iso DLC_JP salida_n01
python rom_hacking/v93_u01/merge_cumulative.py original.iso DLC_JP salida_n01 salida_u01
```

## Verificación efectuada en esta sesión
- 18 EDAT japoneses y PARAM.PBP extraídos lógicamente del archivo ULUS10461.7z: los 19 SHA-256 coinciden con los originales S01/DLC03; cinco grupos de variantes (5,4,4,4,1).
- Cinco grupos de casos sintéticos pasaron sobre las funciones de fusión, XOR y hash virtual copiadas al entorno Python. El archivo de pruebas publicado reproduce dichos casos; no se ejecutó desde un clon completo.
- ISO ZIP disponible al intentar leerla: 390070272 bytes, sin directorio ZIP válido (BadZipFile). No fue posible obtener la ISO original completa ni reconstruir N01/U01 en esta sesión. No hay hash final U01, pruebas PPSSPP ni nuevas entradas traducidas certificadas.
- La integración es conservadora: un conflicto de miembros, cambio desconocido de cabecera o rango externo fuera de un miembro intacto detiene el proceso. No se sabe todavía si los seis START reales superan todos estos controles.
- Las compresiones independientes de los recursos gráficos externos conservan sus bytes históricos; no se certifican con el compresor S02.

Siguiente: ejecutar compilación integral con ISO completa, analizar eventuales conflictos, probar en PPSSPP y después recuperar/recompilar narrativa histórica y resolver desbordamientos de interfaz.
