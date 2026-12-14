# RC13D-P12 — Auditoría de ancho nativo y geometría

P11 reconstruida desde original íntegra, SHA256 d9aab4138f3e8abb4f94c839d80d6c64180118e4ce9fbaaade26faee3b77ab89; ELF 7e18b2a342adb88ff53bc8713082b8810ad9ef2fa673a9b1a956152b7e91fe63.

## Resultados
Ejecución de instrucciones reales 08912214 con delay slots y branch likely en memoria sintética sobre las 1105 cadenas DB: 1105/1105 coinciden con modelo nominal (ASCII 15, espacio 7, caracteres dobles 15 salvo cuatro códigos de 14). 136 JAL a 089123a0, 5 directos a 08912214 y uno a 089123a8; no incluye indirectos. 69 llamadas a 089123a0 precedidas inmediatamente por lookup 08912158 y traslado v0→a0; 62 con ID constante recuperable, 48 medibles con métricas históricas RC12Y y todas discrepantes; 14 casos con símbolos sin métrica.

ID99: 679 px nominal vs 292 px estimados RC12Y. En 08850a18/08850a40, x=trunc((464-679)/2)=-107, ancho=679+16=695, se pasa a rectángulo 088a734c. Repetición en 088bf194/088bf1c4. Con 292: x=86, ancho=308; antes de modificar, medir otras dos líneas de la misma ventana y geometría efectiva. ID74 224→95, ID172 210→87, ID767 105→46, ID768 105→44, ID923 247→109.

Marcador ~@0649@~: 120 px medidos por código antiguo. Las 1630 filas del banco dan 1360 medidas RC12Y, 1348 >120, 8 <120, 4 iguales, 270 desconocidas; recálculo coincide con P09. No se demuestra que cada marcador pase por esta función en gameplay.

Una cadena sintética f0 00 o 81 00 provoca lectura fuera de cadena en offset 2; no se detectó esta anomalía en las 1105 entradas DB probadas. Auditar truncamiento por bytes de nombres/cadenas editables y pares multibyte.

## Prevención
Resolver medición de ventanas FontB con mismo avance y ajuste de pares que dibuja, primero en consumidores confirmados; preservar rutas de otras fuentes, controles, iconos, escala y contexto. No sustituir globalmente. Para caso ID99 calcular máximo de todas las líneas; no forzar ancho único arbitrario. Medir banco expandido sin copiarlo a campos pequeños; limitar I/O y procedencia, no expandir marcadores escritos por usuario sin autorización.

Auditoría reproducible local RC13D_P12_Auditoria_Medicion.zip, 6200 bytes SHA256 2da0ad03c7be02cbd44a96f232e55e981668cb46b680129968bc7db337b3ea79. Incluye script, resultados JSON y mapa de 136 llamadas. Sin ISO ni datos comerciales. Script ejecutado con código de salida 0. No hubo modificación binaria ni PPSSPP en P12, ni resolución comprobada de paliza. P11 intacta; runtime_certified=false, patch_applied=false.
