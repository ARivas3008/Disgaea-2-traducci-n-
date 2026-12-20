# Reproducción del sprite residual: causa aislada en el fundido por profundidad

Fecha: 20/12/2026. Se usa el save state exacto del usuario ULJS00183_1.02_0.ppst; se mantiene privado. No se publican ROM, partida, estado de memoria, recursos del juego ni ejecutable modificado.

## Entorno
- ISO A09H: SHA-256 3dce3b5841fdcdd56db9d39ac90378cbb615bbfe232b650e4a28fcb2489bc0c6.
- PPSSPP 2.0.1 Linux, AppImage oficial x86_64, SHA-256 410bb04b598ff084a469d9cd77885c1c03f190510e9b6875e6a4d9fecc534a78, contrastado contra digest del activo publicado en la API oficial de GitHub. https://github.com/hrydgard/ppsspp/releases/tag/v2.0.1
- Resolución interna 480×272, dos pruebas OpenGL independientes y una software. Save state creado en esa versión; 1.20.4 falla en SaveStart (versión de sección 3 vs 6; también difieren MIPSState y GPUCommon). Se cargó en 2.0.1 sin convertir.
- Se pulsó círculo para cerrar el diálogo de Rozalin y regresar al selector (Llanura de las afueras / El refugio del huraño).

## Hallazgo observado
En la reproducción OpenGL directa A09H_exact2, durante el negro se registraron los siguientes swaps. Umbral de detección: cualquier canal RGB >35.

| Swap pantalla | Muestra FBO anterior | Píxeles >35 | Máximo RGB | Caja PSP |
|---|---|---:|---:|---|
| 105 | 104 | 1 | 48 | 422,64–422,64 |
| 108 | 107 | 1 | 60 | 48,174–48,174 |
| 111 | 110 | 5144 | 253 | 6,0–80,91 |
| 112 | 111 | 1 | 50 | 8,199–8,199 |
| 117 | 116 | 3799 | 202 | 45,0–300,68 |
| 118 | 117 | 3693 | 187 | 210,0–297,66 |

Tras normalizar la inversión vertical del FBO, las seis parejas coinciden exactamente en todos los 391680 bytes RGB. El problema ya está en el FBO antes de presentarlo en pantalla. La repetición con instrumentación de glDraw también reprodujo símbolos, sprites y puntos. La misma ruta de guardado con SoftwareRenderer=True dio 31 swaps de fase negra, máximo RGB 1 y ningún píxel >35. Se trata de un fallo dependiente del backend OpenGL, no de un recurso PMF/TXP corrupto demostrado.

## Cola GE y fundido
El save state contiene 32 MiB RAM, 2 MiB VRAM y registros GPU. Se descomprimió Zstandard directamente; estado original no modificado. En el instante guardado la cola GPUCommon estaba vacía y quedaban dos listas completas de una escena de diálogo. VRAM serializada no equivale necesariamente al FBO residente en GPU host. Al ejecutar la transición se capturaron 130 listas (breakpoint 0x08835504, después de finalizar la construcción de la lista y antes de envío en 0x08835588). Se verificó:
- CLEARMODE 0x701 seguido de render y CLEARMODE 0. Cuadrilátero de limpieza de 512×272 (incluye padding); pantalla visible 480×272.
- En los índices 46..76 aparece un último triángulo strip de cuatro vértices que cubre [0,0]..[480,272], VTYPE 0x800102, textura desactivada, material RGB negro y alfa 254 (0x580000FE). Z de vértices = 0xFFFF. BLENDMODE 0x32, blend activo. La escena se sigue dibujando mientras oscurece/cambia la cámara: esto por sí solo no es un fallo.
- La prueba de profundidad permanece habilitada durante ese quad en el tramo de escena. En el hook GL se observaron GL_DEPTH_TEST habilitada y GL_GEQUAL (0x206). En el estado GE inicial: ZTESTENABLE 1, ZTEST 7 (GEQUAL). No se atribuye cada sublista no capturada a un estado reconstruido exacto.
- La capa negra debería dejar un RGB de 0 o 1 (material alfa 254). No debería conservar un sprite max RGB 253.

## Experimento causal, solo RAM de la sesión
En dos ejecuciones con intérprete y breakpoint iguales se capturaron 105 listas cada una. Se detectó exactamente la firma del quad de fundido en 31 listas consecutivas (46..76) de cada ejecución. En el tratamiento se reemplazaron dos órdenes redundantes TEXFILTER 0xC6000101 (ya establecida con el mismo valor anteriormente en las 31 listas), antes y después del quad, por las órdenes ZTESTENABLE 0x23000000 y 0x23000001 respectivamente. Así se deshabilita el depth test solamente para el quad negro y se restablece para los siguientes dibujos. No se modificó ninguna ISO, textura, luz, texto o archivo de guardado. La prueba se limitó a esa firma y al alfa 254.

| Métrica FBO durante 31 muestras alineadas | Control OpenGL | OpenGL sin Z-test durante quad |
|---|---:|---:|
| Muestras | 31 | 31 |
| Muestras con RGB >35 | 6 | 0 |
| Muestras con máximo RGB =1 | 23 | 30 |
| Máximo RGB observado | 253 | 7 |
| Modificaciones de lista en RAM | 0 | 31 |

La primera muestra en ambas ejecuciones aún pertenece al fade anterior (RGB máximo 7); después, el tratamiento mantiene máximo 1 en las 30 restantes. El control repitió los seis defectos vistos en la primera ejecución, con las mismas cajas y cuentas de píxeles. Ambas regresaron al selector. Esta intervención causal confirma la implicación de la prueba de profundidad en el quad de fundido. La capa puede no cubrir ciertos fragmentos con profundidad extrema en OpenGL. No se afirma qué instrucción interna exacta del backend provoca el rechazo; para distinguir un error original de un caso límite del renderer aún falta reproducir la misma secuencia en la ROM japonesa sin reutilizar RAM parcheada. No se ha verificado que el salto del PMF tenga exactamente la misma causa.

## Reproducción
Los datos de píxeles y hashes de capturas están en exact_result.json; los datos fuente privados no se publican.
1. Compilar hook_dense.c como biblioteca LD_PRELOAD con gcc -shared -fPIC -O2 -ldl. Es la adaptación SDL3 del hook previo.
2. Ejecutar PPSSPPSDL 2.0.1 con --state=/ruta/privada/ULJS00183_1.02_0.ppst --cpu=interpreter --graphics=gles y escala interna 1x. Activar el depurador local con RemoteDebuggerOnStartup=True, RemoteDebuggerLocal=True y RemoteISOPort distinto por perfil. Configurar QA_DIR=<directorio de perfil>/frames, QA_GL_TRACE=<directorio de perfil>/gl.tsv, QA_ISO y QA_TRACE como el hook previo; ejecutar y lanzar el cliente dentro del mismo entorno de red.
3. Ejecutar python experiment_depth.py <perfil> <puerto> baseline para el control y python experiment_depth.py <otro-perfil> <puerto> patch para el tratamiento estrictamente temporal en RAM.
4. Usar verify_exact.py para verificar los resultados en los directorios de captura indicados; exige Pillow y NumPy.

**Decisión:** no limpiar VRAM globalmente ni eliminar sprites de las colas; probar una corrección específica al render del plano fundido en el generador GE, con restauración de estado, antes de integrar una A09I acumulativa. Hasta entonces usar SoftwareRenderer como control, no como parche de ROM.
