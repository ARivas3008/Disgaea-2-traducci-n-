# V92-C02 — Reinserción narrativa consolidada de SCRIPTPACK, START y DLC

## Evidencia local
364/1704 bloques completos estáticamente, uno parcial (evento 102); 207 nuevos (60 conversaciones multipágina, 140 de START base, 7 variantes específicas DLC). Los 60 añaden 780 registros nativos y se consolidan con C01: 2722 registros en 17 TALK. Se preservan prefijos, cierres, metadatos, recursos hermanos; solo se refluye el tramo de líneas consecutivas separado exclusivamente por 02 y nunca se reduce el número de páginas original. Cinco candidatos quedan pendientes de conservar sus pausas. Se cotejaron las tres secuencias de texto con el maestro fijado mediante FNV-1a y cada fuente nativa.
 
START base: 140 registros. Cada una de las cinco variantes DLC conserva sus propios recursos y contiene 140 registros reinsertados: 133 idénticos al base y siete propios. Se reconstruyeron los 18 EDAT y se comprobó descompresión LZS y recursos hermanos. El paquete de deltas local Disgaea2_V92_C02_Reinsercion_Consolidada.zip (hash en QA.json) incluye aplicadores y compresor, y ambos aplicadores fueron ejecutados de extremo a extremo. El ZIP se entregó en el chat; no se publican los archivos comerciales completos.

## Reproducción desde el maestro
El reproductor de este directorio usa los formatos de P05, la fuente V91 como métricas, y los planes de C02. Requiere original SCRIPTPACK.DAT, C01.DAT, START_JP.LZS y carpeta ULJS00183 original. Produce el SCRIPTPACK consolidado y START decodificados de cada variante, con verificación de hashes. Este reproductor de GitHub es equivalente al ensayo local y no se ha ejecutado de extremo a extremo; el ZIP local probado sí genera los START comprimidos y los EDAT.

```sh
python rom_hacking/v92_c02/rebuild_c02.py SCRIPTPACK.DAT SCRIPTPACK_C01.DAT START_JP.LZS ULJS00183 salida_c02 --allow-experimental
```

No se ha reconstruido la ISO, aplicado la fuente ni certificado el motor/PPSSPP. Los diálogos que faltan, los controles especiales, los campos de sistema y los gráficos se mantienen pendientes. COVERAGE.json distingue las 1704 entradas. No afirmar 100% ni versión lista.
