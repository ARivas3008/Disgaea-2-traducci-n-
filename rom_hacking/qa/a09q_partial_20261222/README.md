# A09Q parcial acumulativo — revisión real de texto, 22-12-2026

Base: XDelta A09O y ZIP A09M aportados por el usuario, validados por SHA-256. No se reintroducen archivos comerciales en GitHub. El parche ISO se genera desde el original japonés, **no es un actualizador incremental A09O**. La corrección no utiliza imágenes de IA.

## Correcciones instaladas y verificadas estáticamente

- Tres filas activas del banco narrativo: UNDERSTAND → ENTIENDES, COUNTER → CONTRA y NEXT → SIG. Conservan sus 128 bytes, identificador, prefijo y terminador. Se comprobaron 47 referencias (30 registros físicos distintos). Las nuevas anchuras medidas con los avances FontB son inferiores a las anteriores. Las copias antiguas no referenciadas del banco se dejaron intactas.
- EBOOT: dos marcadores de Conejo, con actualización de los valores de anchura de 10 bits comprobados contra la rutina de cálculo anterior. START_JP: campo de descripción del registro 492 de mitem.dat, misma extensión comprimida; todos los demás miembros son idénticos.
- DLC: se corrige el mismo campo de mitem.dat y se elimina la frase inglesa duplicada de un diálogo identificado por evento 1465, registro 1716. Se conserva el resto del cuerpo, controles y registros; los 18 archivos se agrupan en cinco variantes. Cada nuevo EDAT fue reconstruido en memoria desde su delta y comparado exactamente contra el destino calculado. La compresión puede cambiar la extensión; se comprueba el archivo START, la cabecera NISPACK y la igualdad de los restantes miembros.
- El XDelta fue verificado sobre la ISO original: SHA de la fuente, SHA del resultado A09O, SHA del nuevo objetivo y comparación independiente de todos los bytes fuera de los ocho rangos autorizados. No se entrega ISO ni EDAT.

## Alcance pendiente y base DLC

**No es una versión integral.** No se han corregido los paneles dinámicos, fuentes, audio, cartelas japonesas, créditos gráficos ni paginación de todo el juego. No se ha efectuado prueba PPSSPP. Las dos cartelas aún deben identificarse. Dos registros adicionales del máster que contienen COUNTER no contienen la palabra inglesa en su banco activo A09O y no se modifican por coincidencia editorial sin comprobar el contexto. El máster histórico se conserva: los cambios se describen como un overlay y deben integrarse en la futura regeneración editorial.

El ZIP de DLC incluye deltas desde A09M, no desde DLC japoneses originales. `MANIFIESTO.json` asocia cada uno de los 18 nombres con el delta de su grupo y los SHA de fuente/destino. No aplicar sobre otros archivos. El XDelta ISO sí es acumulativo desde JP original.

## Reproducción privada

Preparar directorios `upload`, `a09q_work`, `deliverables` en una carpeta de trabajo. En `upload` colocar los archivos exactos A09O/A09M; en `a09q_work` colocar los scripts de esta carpeta y el original japonés propio como `source.iso`. Copiar desde esta rama las dependencias preexistentes: `rom_hacking/a09e/vcdiff.py`, `rom_hacking/a09e/native_b.py`, `rom_hacking/a09f/fit.py`, `localizacion/A09B/exact_lzs.cpp`, `rom_hacking/v93_u03/compress_opt.cpp`. Compilar los dos C++ en `a09q_work` con `g++ -O3` y nombres `exact_lzs` y `compress_opt`. Ejecutar desde la raíz de la carpeta de trabajo:

```
python a09q_work/build_delta.py
python a09q_work/build_dlc_delta.py
```

Los manifiestos de QA identifican los resultados. La verificación es estática, no sustituye las pruebas de ejecución. No etiquetar como release definitiva.
