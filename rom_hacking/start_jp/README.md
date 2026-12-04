# Disgaea 2 Portable — ROM hacking START_JP.LZS
Auditoría y parche experimental, 2026-12-04. Punto de continuidad para la integración definitiva de la traducción.

## Evidencia
- ISO japonesa original: PSP_GAME/USRDIR/START_JP.LZS, 5,012,594 bytes.
- Los 18 EDAT JP son NISPACK no cifrados en los archivos suministrados. Cada uno contiene sound_02_jp.dat, cutinPack.dat y start_jp.lzs.
- 5 variantes JP: 00–04, 05–08, 09–12, 13–16, 17. 7 EDAT US usan start_us.lzs; no se modificaron.
- LZS: cabecera de 16 bytes, extensión dat, longitud descomprimida (offset 4), longitud comprimida menos 4 (offset 8), marcador escape (offset 12). Copia LZ con distancia/longitud de 8 bits.
- DAT interno: contador u32, cabecera de 16 bytes, registros de 32 bytes (final relativo al inicio de datos + nombre de 28 bytes). 21 recursos.
- El archivo START base y cada variante DLC comparten recursos idénticos, incluidos InProgramTxtDB.dat, HABIT.dat y fuentes. Otros recursos contienen diferencias de DLC. Ver validacion.json.
- Hipótesis de recarga de recursos: sólida por estructura, no demostrada dinámicamente. No se identificó una bandera de idioma ni se modificó EBOOT.

## Aplicar la prueba
Extraer ULUS10461.7z usando 7-Zip; conservar la carpeta ULJS00183 original. Desde este directorio:
```sh
python apply_probe.py "ruta/ULJS00183" "DLC_PRUEBA"
```
El parche exacto modifica únicamente HABIT.dat, registro 0, offset 0x8: 無職 -> Sin oficio (referencia editorial: translation/es/system/v3/SISTEMA_ES_V3_A1.tsv, main SHA 58792330096cc3aced7da89865e54f5e29682b8f). Se verifica el hash de cada START y se conservan los otros archivos del EDAT. No instala el DLC ni modifica PARAM.PBP. Mantener ese archivo original y hacer copia de seguridad antes de probar.
En PPSSPP, cerrar juego, copiar los EDAT de prueba en la carpeta existente de DLC ULJS00183 junto a su PARAM.PBP original. No cambiar partidas. Arrancar, comprobar menú/personajes/diálogos/objetos y buscar la entrada Sin oficio en los especialistas de objetos, si está disponible; probar con y sin DLC y reiniciar. No se ha verificado si la fuente original muestra correctamente ASCII español ni si la entrada es visible en el juego.

## Herramienta general
```sh
python start_jp_tool.py inspect "ruta/DL_JP_00.EDAT"
python start_jp_tool.py extract "ruta/DL_JP_00.EDAT" "extraido"
python start_jp_tool.py patch "ruta/ULJS00183" "DLC_ES" --base "START_JP_original.LZS" --translated "START_JP_traducido.LZS"
```
El último comando necesita el START español binario real. Solo traslada recursos que sean idénticos al original JP y de tamaño compatible. Registra recursos bloqueados si difieren o cambian de tamaño. Por defecto no escribe los EDAT cuando hay recursos bloqueados. Para autorizar una salida parcial se puede añadir --allow-partial (no equivale a traducción completa).
Para recursos distintos, preparar versiones traducidas específicas por variante en carpetas nombradas con el SHA256 de START original y usar --overrides ruta. Exige exactamente el mismo tamaño de cada recurso; no reubica punteros internos, no integra texto editorial automáticamente. Una reconstrucción de recursos de tamaño variable necesita ingeniería adicional. No copiar START de la ISO sobre los DLC ni usar start_us.lzs en la edición JP.

## Estado
18/18 EDAT comprobados estáticamente mediante la prueba; cinco variantes descomprimidas y reempaquetadas; otros 20 recursos y archivos hermanos intactos. Los hashes de salida reproducibles están en validacion.json. No se realizó una ejecución en PPSSPP ni se resolvió la localización completa: el binario español no estaba disponible en los adjuntos ni en el árbol main inspeccionado. No sustituye al parche definitivo.

## Continuidad y criterios de cierre
1. Conservar originales y verificar sus hashes contra validacion.json. No versionar ISOs, EDAT completos, fuentes o recursos originales.
2. Compilar la traducción editorial final desde translation/es y registrar commit, hashes de entradas y salida START español.
3. Ejecutar patch sin --allow-partial en un directorio nuevo; inspeccionar patch_report.json. Resolver diferencias de script00.dat, talk00.dat, tablas de personajes/habilidades/objetos/escenarios y demás recursos por variante, preservando IDs, códigos de control, punteros y datos exclusivos.
4. Si cambian tamaños, implementar y probar reconstrucción del DAT y reubicación interna por formato antes de autorizar esa salida; no rellenar ni truncar arbitrariamente.
5. Validar los 18 EDAT y los recursos hermanos, además de probar en PPSSPP sin DLC, con cada variante y con todos activos. Verificar persistencia del español tras arranque en frío, reinicio, carga de partida, activación y uso de DLC, diálogos, menús, fuentes y contenido exclusivo. Guardar evidencias y hashes.
6. Solo declarar completo cuando no existan bloqueos ni regresiones. La prueba estática no demuestra causalidad de la recarga ni éxito en emulador.

Este directorio conserva las herramientas y el manifiesto del ZIP Disgaea2_START_JP_ROM_Hacking.zip. La referencia de validación es histórica, no una nueva ejecución en emulador.

## Punto de continuidad: cierre editorial V90-P09
La revisión editorial del inventario recuperado está cerrada: 1.704/1.704 bloques narrativos y 6.108/6.108 registros de sistema (7.812/7.812). Véase [informe V90-P09](../../translation/es/revision/REVISION_V90_P09_LOTE10_CIERRE.md). El siguiente trabajo es técnico, no repetir la traducción. El [prototipo tipográfico V91-P01](../../tools/font/v91_p01/README.md) registra 31 glifos y asignaciones aún sin certificación en el motor. Se verificó nuevamente la lectura del START original de la ISO (LBA 249824, 5.012.594 bytes, SHA-256 16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18): 9.809.296 bytes descomprimidos, 21 recursos. No se ha generado un START español completo ni verificado la persistencia del idioma. Siguiente hito: fijar codificación y métricas de fuente, implementar reinserción por formato, validar START base y luego las cinco variantes DLC. No confundir cierre editorial con compilación binaria.
