# RC12P — betatesting diagnóstico adicional en PPSSPP

Fecha 2026-12-09. PPSSPP 1.20.4 Linux, Xvfb 960×544, OpenGL software, SDL dummy, sonido no audible, directorios de configuración separados.

Candidata gráfica combinada de partida: 717085268 bytes, SHA-256 12ae8a4fd66f9d5b5c1b9d773b7023f711191c7f69830c697227a8685745cacc. Contiene 20 recursos gráficos (17 carátulas, prólogo RC12F, FIN, atlas RC12P) y remapeo MIPS. No contiene los deltas narrativos, FontB RC11T ni DLC recuperados. Faltan 137274796 bytes de la ISO original de 854360064 bytes.

## Pruebas ejecutadas
- Copia diagnóstica A: se omitieron las dos llamadas a apertura de archivos de sonido, VA 0x08827258 y 0x08827268, preimagen 0x0e20a1bb. PPSSPP arranca; errores repetidos BADF en sceIoLseekAsync y sceIoPollAsync. No se llega a diálogos.
- Copia diagnóstica B: se restauraron esas llamadas; se omitió únicamente la llamada de inicialización completa de sonido en VA 0x08913a5c, preimagen 0x0e209c6f. Arranque y presentación NIPPON ICHI SOFTWARE PRESENTS observados; después pantalla negra; acceso de memoria fffffffa ignorado por PPSSPP. No se alcanzó menú tras intentos de avance y aceleración. No se considera corrección.
- Copia diagnóstica C: extensión dispersa con ceros hasta 854360064 bytes, se omitió llamada a segundo archivo 0x08827268. Now Loading observado, errores BADF repetidos. Los ceros no son datos auténticos ni constituyen recuperación del original.
- Copia diagnóstica D: se restauró la llamada anterior, sin bypass de audio, manteniendo extensión dispersa exclusivamente diagnóstica. Now Loading observado y persistente durante observación y aceleración. No se vio transición a diálogos.
- Control JP: prefijo original sin cambios en el ELF ni gráficos, con la misma extensión dispersa. Now Loading observado. Captura idéntica byte a byte al caso D.

Capturas reales RC12P_loading.png y JP_loading.png: ambas SHA-256 1f49f571a23679ed7d3025f6a49088e8ad7bee9c93a483b1b59ce0b1bf5f7036. Capturas disponibles en conversación, no incorporadas a este commit. Procesos PPSSPP/Xvfb terminados. No se publica ISO, no se incorpora ningún bypass ni relleno al parche.

## Conclusión
Resultado INCONCLUSO, no PASS visual: no se alcanzaron los diálogos. La copia japonesa de control comparte el bloqueo de carga bajo las condiciones de la prueba; no permite aislar la corrección de nombres como causa. Es necesario recuperar la ISO íntegra y la cadena narrativa/FontB/DLC, después ejecutar las escenas reales y documentar recortes y colisiones. No sustituir rama canónica ni autorizar distribución. release_allowed=false.
