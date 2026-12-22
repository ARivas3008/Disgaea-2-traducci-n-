# QA A09O — posible duplicación de música en transiciones de combate

Fecha: 22/12/2026. Estado: **incidencia abierta, no reproducida con captura de PCM**.

## Síntoma
El usuario indica que el sonido se duplica al entrar o salir de un combate. No se dispone todavía de una grabación de esa transición ni del número de veces que ocurre. No confundir aparición de residuos de framebuffer GE con mezcla de audio PCM; ambas rutas requieren pruebas independientes.

## Resultados de la comprobación binaria efectuada en la sesión de diagnóstico
Se verificaron los hashes de las tres fuentes privadas (los binarios no se publican):
- JP ULJS00183: `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`.
- A09N: `bc1726cb707999ec2d9dcdac92f3cacdb278537838d9b95cced67000cec1936f`.
- A09O: `17634897e593eaa317ebfc2aa44ef88be41bff01af9fca34eba4eb184c24a547`.
- Delta A09O: `2f30069290082aefb0afb56511f3aa6e7e82fa35995a8ae4edc88566449a4221`.

Inventario ISO9660: 47 archivos por versión. SHA-256 de cada miembro comparado.
- De A09N a A09O solo difiere `/PSP_GAME/USRDIR/ANMPACK.DAT`; 46/47 miembros idénticos.
- `SOUND_01_JP.DAT` (199 557 121 bytes) y `SOUND_02_JP.DAT` (16 385 bytes) son idénticos por SHA-256 entre JP, A09N y A09O. No hay modificación de los bancos en el último salto ni frente al original.
- Los nueve PMF (ICON1 y MOV00–MOV07) conservan los mismos paquetes de audio PES detectados por análisis de sectores de 2048 B (hash de la concatenación de paquetes de audio por archivo, igual a JP); sus recuentos son 118, 886, 806, 1352, 781, 944, 253, 2398 y 110.
- EBOOT.BIN, SCRIPTPACK.DAT, START_JP.LZS y START_VM_JP.LZS son idénticos A09N→A09O, pero no JP→A09O. Por ello, el examen estático no excluye una condición de ejecución heredada de integraciones anteriores.

Fuentes cruzadas: `../a09n/QA_DELTA.json`, `QA_DELTA.json`, `QA_CONEJO.json`, `README.md`.

## Historial de transiciones de batalla
- `../buffer_transition_a09h/STAGE_RESET.md`: en PPSSPP 1.20.4, comparación A09H/JP, 21/21 lecturas ISO iguales (incluidos los rangos SOUND_01_JP.DAT) al entrar a la tercera etapa; 13/15 iguales al salir al título, con las dos diferencias pertenecientes a TXPPACK.DAT. Las 720 capturas eran de pantalla, no de audio.
- `../buffer_transition_a09i/A09I_REPORT.md`: el cambio A09I inspecciona y ajusta una firma de la lista de órdenes GE durante el fundido (profundidad/quad); no se registran las llamadas de inicio y parada de música ni el PCM. No constituye una corrección de audio.
- A09J documenta cambios textuales que conservan controles opacos y sectores de audio PMF; A09K realinea START; A09L–A09O declaran cambios editoriales, de guardado y gráficos. Ninguno de esos informes certifica ausencia de duplicación musical al entrar/salir de una etapa.

## Hipótesis pendientes (no fallos demostrados)
1. Dos instancias BGM activas o canal anterior que no termina al cambiar de escena.
2. La misma pista reiniciada antes de detener su reproducción previa (eco desplazado), o transición de volumen intencional.
3. Repetición de fragmentos PCM por desincronización/underrun de emulación, sincronía, velocidad o backend de audio.
4. Estado rápido antiguo que restaura canales y ejecutable anteriores. Un guardado normal y un reinicio completo son el control apropiado.

## Protocolo de comparación
Usar guardado normal equivalente, arranque limpio, mismo mapa, ruta de entrada, salida a aldea/título y volumen. Registrar modelo/versión de PPSSPP, velocidad normal, backend y latencia de audio y si los efectos de búfer gráfico están activos. Desactivar avance rápido mientras se mide. Repetir entrada y salida al menos tres veces por versión (JP, A09N, A09O; A09H/A09I si procede). Capturar audio y marcar tiempo de cambio de escena. Distinguir una coincidencia entre dos pistas, una duplicación desfasada y repetición de bloques; los dos canales estéreo por sí solos no indican duplicación. Si solo hay repetición en A09O, revisar la exactitud del escenario y configuración antes de atribuirlo al atlas; si existe en A09N, seguir el historial anterior. Si también ocurre en JP con la misma configuración, investigar la emulación y el comportamiento original. Para aislar la causa de una mezcla, se necesita evidencia temporal de inicio, parada y volumen de los canales.

**Criterio de cierre:** evidencia comparativa real en transiciones de combate sin superposición no intencional ni repetición PCM persistente, en entradas y salidas; si es intermitente, dejar explícito el número de repeticiones. No se declara corregido, no se cambia la ROM, no se modifican DLC, ni se retoca GE por sospecha exclusivamente auditiva.
