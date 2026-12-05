# V93-S02 — Corrección LZS nativa

El compresor anterior generaba referencias solapadas que no usa el original (39.119 en START base sin cambios). El control negativo reproduce la corrupción de etiquetas sin modificar los datos descomprimidos. Limitar longitud a distancia y a 254 bytes produce exactamente los seis START originales (base y cinco DLC); el menú de la candidata completa muestra las opciones correctas en español. La pantalla de configuración abre correctamente, pero hay recortes y solapamientos de texto por dimensiones de interfaz todavía no adaptadas. No se certifica el motor completo.

## Reproducción
Python 3.11+, numpy, g++ C++17. Desde el clon, con ISO ULJS00183 y carpeta de 18 EDAT + PARAM.PBP originales:

```sh
python -m pip install numpy
python rom_hacking/v93_s02/apply_native.py original.iso DLC_JP salida_v93_s02
```

El modo predeterminado aplica los 3.807 candidatos estáticos (3.787 escrituras, 20 idénticos) y los 42 glifos exactos. --fixed-only permite el control sin tabla variable. La salida no debe existir. El aplicador verifica los hashes de entrada y reproduce exactamente la compresión original de los seis START antes de modificarlos; exige que todas las referencias sean no solapadas. Regenera 18 EDAT conservando los miembros no traducidos y deja intacto PARAM.PBP. Las 304 ocurrencias de campos divergentes entre variantes no se sobreescriben.

La ISO usa una extensión nueva al final, alineada a 16 sectores: START pasa de LBA 249824 a 417168. Se actualizan ambas representaciones endian del directorio ISO9660 y del tamaño del volumen; el resto del original se conserva, y se verifica reversión al hash original. El script genera QA.json detallado. Una reproducción independiente produjo el mismo SHA-256 de ISO. No se publica ROM ni EDAT. Este lote sustituye el algoritmo LZS de V93-S01 para nuevas compilaciones, no sus archivos históricos de investigación. Aún faltan narrativa, gráficos, 1.204 desbordamientos, 1.097 entradas adicionales y la validación de interfaces/DLC en el motor.
