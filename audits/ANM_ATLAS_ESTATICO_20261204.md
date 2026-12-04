# ANM — extracción de atlas estática, 2026-12-04

Base main d7dd130a547de93b6507ee205f2cf470b35a6411; continuidad V91-P02 y avances V92-P06-B preservados. ISO original de 854360064 bytes SHA256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55, verificada al descomprimir el ZIP del proyecto. Visual 05 y DLC 02 completos no disponibles en los archivos de esta sesión; no se superpone ni sustituye ningún parche.

## Resultado ejecutado
- 565 recursos externos, 1323 bloques; 73 bloques comunes adicionales de START_JP.LZS/anm0000.dat.
- 3416 planos con reconstrucción de índices idéntica a sus bytes originales, 849 planos distintos deduplicados por dimensiones, profundidad e índices, 3178 tablas CLUT (928 distintas por SHA256).
- 14368 pares candidatos plano/banco CLUT por ocurrencia, 4679 distintos. No constituyen vínculos de paleta/fotograma certificados.
- 143 planos distintos de START representados en hojas de contacto con un banco candidato por plano (puede proceder de un duplicado externo). Es una criba visual preliminar, no inspección de todas las variantes. Se ampliaron cuatro planos con CLUT de START.
- 0 modificaciones de la ISO o de los parches heredados; 0 traducciones reintegradas; no betatesting.

## Formato
ANM: contador LE inicial y bloques sucesivos desde +16, longitud incluye el campo de tamaño. Cabecera interna de 60 bytes; tablas CLUT (8 bytes) y textura (12 bytes), finales de datos referidos al comienzo del campo de longitud, no al comienzo de la cabecera interna; último plano termina al final del bloque. Se conserva cualquier espacio intermedio sin interpretarlo. Desentrelazado de 16 bytes por 8 filas cuando flag=1; flag=0 lineal; 4 bits con nibble bajo primero y 8 bits directos. Se comprueba la operación inversa en cada plano. La semántica de los fotogramas, selección de bancos, blending y alpha del motor sigue pendiente, aunque se usan los cuatro bytes de color sin normalización para previsualizar.

## Reproducción
Desde la raíz del repositorio, Python 3, NumPy y Pillow:
```sh
python tools/anm/extraer_atlas.py original.iso salida_anm
python tools/anm/extraer_atlas.py original.iso salida_anm --png
```
La primera ejecución se comprobó con las funciones de lectura/descompresión del auditor previo reproducidas en memoria. La opción PNG es para uso local; las hojas de contacto examinadas se generaron separadamente, no se ejecutó exportación de las 4679 variantes. No distribuir imágenes comerciales. ATLAS.tsv regenerado: 3416 filas, 1178511 bytes, SHA256 f91da9d3a3688cebb9122d6358f7b08694ec8d515aacbef8e70a3388b620ce1a, blob Git d01cfb42ab2c157833654adf3fd354d03078e6b9. El catálogo completo se entrega localmente y no se afirma publicado. Los offsets del TSV son relativos al miembro ANM descomprimido.

Próximo requisito: resolver los enlaces rectángulo/fotograma/CLUT y visibilidad de los marcadores antes de editar. La tabla de candidatos no certifica traducción ni integración. No se inicia mapas antes de cerrar el bloque ANM.
