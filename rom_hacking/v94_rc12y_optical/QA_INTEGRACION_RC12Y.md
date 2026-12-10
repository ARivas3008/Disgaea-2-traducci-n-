# RC12Y — Implementación de la tipografía aprobada
El usuario aprobó la columna RC12Y (no la alternativa más agresiva). Se recuperó la tabla de pares de pares_RC12Y.tsv del ZIP aprobado, SHA-256 9c46583b0784674746d29043c76f07a8f056a051cae40899dfea5c6331f766a0. 5329 pares verificados contra representación empaquetada, 3864 ajustes -1, 294 -2, 33 -3, 1138 sin cambio. Glifo q 2518 con referencias FNT 82 y 9174: espejo horizontal exacto de p en el ancho ocupado. Los otros 2591 tiles no cambiaron. Se conserva el tamaño nativo, el espacio independiente y la acumulación narrativa/gráfica.
 
## Integración 
La cadena de instalación parte de la ISO JP original ULJS00183 SHA afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. RC12U completo, después RC12V (hook permanente en el renderizador genérico FontB), después RC12Y (tabla aprobada y q). El instalador comprueba todos los hashes intermedios, preimágenes, compresión y SHA final. No se distribuye ISO ni EDAT completos. 
- ISO final: 3d68f8baffcbefd58eb027012d8d6d669b7be971a3158e51ecd81dfb253d3bff.
- START: 4965629 bytes, margen 46965, SHA 92ad5df59bbb2ee7c833166842bf7592a86d3f21586fdcf0e58e429b8f610017.
- EBOOT: ec17f7dae7a4a38683e731d4b0d8506391980b5635dac3bc0f6c92c4759a41ef.
- Tabla: 6eac9909b0070dba0d34aa6bea908784cb20f7d15c7bbebd43679b2171fecde7.
- Se verificaron los 6 blobs de fuente modificados frente a la compilación local.
 
## QA
Dos instalaciones completas desde cero, con y sin DLC, en Linux usando el mismo motor Go: ambas ISO idénticas a la reconstrucción independiente. 18/18 DLC y PARAM.PBP verificados contra hashes históricos RC12P. Los recursos font DLC no se han adaptado a RC12Y; se preservan sin cambios. Go test: cinco PASS y una SKIP por fixture RC12P específico no preparado en esta sesión.
PPSSPP 1.20.4 real: título, opciones, cambio de cursor A/B, inicio de prólogo. Cero coincidencias de Bad memory access, Bad execution, outside ISO, Stopping emulation, ATRAC_NO_DATA y UNKNOWN_FORMAT durante la sesión. Audio dummy. No se certifican todos los renderizadores, q en pantalla de juego, recuadro inferior de NPC ni campaña, DLC activos o GUI Windows real. El truncamiento de los oficios NPC y la traducción de demás menús siguen pendientes. La aprobación de muestras es editorial, no certificación integral.
 
## Entrega
- EXE Windows x64 autónomo: Disgaea2_RC12Y_Parcheador_Acumulativo.exe, 27202560 bytes, SHA-256 4d0f1fed1279beeff78c2583d15f2ab99a3c3baef8d042993f710f7274bb68a0.
- Respaldo local: Disgaea2_RC12Y_Respaldo_Acumulativo.zip, 27584690 bytes, SHA-256 49140ceed7abfacaf6ee1c81acf158962f5107c8966fd06b0524d347c177ad58. 49 archivos, incluye los 12 deltas y código fuente exacto, evidencia visual aprobada y capturas PPSSPP. ZIP comprobado. No se transfirió el ZIP binario a GitHub; fuentes y plan están publicados en la rama acumulativa rc12u-espaciado-nativo.
release_allowed=false. No se fusiona la rama canónica de release hasta QA.
