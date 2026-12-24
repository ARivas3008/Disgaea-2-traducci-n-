# A09AG — Auditoría de rendimiento y estabilidad temporal
Fecha: 2026-12-24 (Lima). Estado: análisis estático reproducido; rendimiento en ejecución NO certificado.

## Reproducción binaria
Se aplicó localmente el VCDIFF acumulativo A09AG (207 ventanas) sobre la ISO JP original.
- ISO JP SHA-256: afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55
- Delta SHA-256: 7749f0c07102ab52877152c367561e5a399d9ed7cd9c08d73eba4b5eab5cb282
- ISO ES SHA-256: 83ccd6f099cb2bb18d89444ac08e7a5fb1df125f39ff4b9bdaa19099b49cad3a
- 47 archivos ISO en ambas, 22 diferentes, 25 idénticos; único archivo con sector inicial distinto: EBOOT.BIN.
- ISO: 854360064 -> 864159744 bytes. EBOOT: 1611136 (~PSP) -> 5107712 (ELF). No confundir el tamaño de disco con memoria activa: ELF mantiene el segmento principal de 5 486 592 bytes de memoria y agrega siete PT_LOAD con 41 784 bytes de archivo / 43 648 de memoria. El EBOOT original declara ese mismo tamaño de segmento principal en su cabecera PSP.
- START_JP.LZS: 5012594 -> 4912702 bytes; tamaño declarado descomprimido 9809296 -> 9777648. START_VM_JP.LZS: 1399871 -> 1403717, tamaño declarado descomprimido idéntico (0x2e40b0 bytes).
- MAPPACK.DAT (45 315 469 bytes), SOUND_01_JP.DAT (199 557 121 bytes), SOUND_02_JP.DAT (16 385 bytes), CUTINPACK.DAT y DIS2_PSP_DATA son idénticos byte a byte. Los iconos de guardado SAVE000.PNG, SAVE001.PNG, NSAVEICON.PNG también.
- Comparación NISPACK de 1106 miembros, 81 diferentes: ANMPACK 36/337, SHORTANIMEPACK 1/156, TXPPACK 27/220, SCRIPTPACK 17/34, MAPPACK 0/287, CUTINPACK 0/72. Los 64 miembros modificados de paquetes gráficos mantienen tamaño y offset originales; los 17 TALK están reempaquetados y suman 889845 bytes menos; no hay aumento del tamaño externo de estos paquetes. Esto descarta aumento en volumen de estos mapas o archivos SOUND; no descarta coste dinámico de dibujar o descomprimir un recurso.

## Código sospechoso (verificado en ELF A09AG)
- 0x08912280: rutina de anchura/kerning, recorrido hasta NUL con lecturas de tablas y control de caracteres multibyte. 77 referencias directas J/JAL encontradas en segmentos ejecutables (candidatas, no frecuencia de llamadas).
- 0x08921530: reconoce formato de marcador de banco, convierte cuatro dígitos, y consulta tabla por índice; si no es válido pasa al recorrido de anchura. 21 referencias directas J/JAL candidatas.
- 0x08d40500: envoltorio de medición numérica introducido por A09AF (tools/fix_af.py), ejecuta medición y escaneo adicional de los dígitos bajo condiciones específicas; una referencia directa encontrada. El coste por string normal es lineal, no hay evidencia de I/O en estos tres caminos examinados. No se ha medido cuántas veces se llaman por frame.
- A09AF redirigió medición de cuadros a 0x08921530 y retocó el anclaje; A09AG reempaquetó TALK y banco. Hipótesis principal: repetir medición/dibujo de textos de listas largos durante transiciones; secundaria: descompresión, inicialización de capas, compilación de shaders/cache o consulta de DLC/guardados. No se ha probado causalidad.

## Matriz de prueba A/B obligatoria
Mismo dispositivo / PPSSPP 1.20.4 / backend / resolución 1x / sin posprocesado / frameskip 0, velocidad normal, reloj PSP automático, sin trucos. Original JP y ES A09AG por separado con partida normal equivalente, luego A09AF y versiones previas si hay regresión. No compartir estados antiguos entre binarios. Mantener audio y efectos, sin hacks de descarte de buffers.
1. Inicio: reposo y abrir/cerrar cargar partida (0/1/múltiples guardados; medir y comparar también con DLC y sin DLC legítimamente instalado).
2. Pueblo: reposo 30 s; entrar/salir del selector de lugares 10 veces; cambiar pestañas y regresar.
3. Combate: despliegue, comandos, habilidades, ataques, Geo, final/retorno al pueblo; probar efectos y diálogos largos.
4. Mundo de objetos: subir nivel, eventos, resultados y portales; Asamblea Oscura: listas, votación; creación de personajes; menú de equipos.
5. Primera y segunda apertura de cada menú (cache fría/caliente); 3 repeticiones del conjunto.
6. Métricas: FPS + velocidad, media, percentil 95/99 del tiempo de cuadro, cantidad de cuadros >25 y >33.3 ms, duración de la caída y transición. Usar captura de frame stats/log de PPSSPP si disponible. 60 FPS ~16.67 ms. El contador 59/60/61 aislado no demuestra una regresión; objetivo es velocidad 100% y tiempos de cuadro consistentes comparados con JP (las pausas nativas también se registran).
7. Perfilar CPU/GPU y llamadas de anchura; si se confirma exceso, cachear anchos de cadenas inmutables o medir una vez al construir/actualizar lista, invalidando por fuente, kerning, idioma, string dinámico y DLC. No alterar reloj nativo, música, efectos ni lógica de juego para maquillar contador.

## Entorno y limitaciones
Se verificó la AppImage suministrada (v1.20.4). Intento de arranque gráfico Xorg dummy: no fue posible crear sockets del servidor X. Intento SDL offscreen: Vulkan no encontró dispositivo; SDL no pudo inicializar PulseAudio. No se pudo ejecutar la matriz ni medir FPS, tampoco replicar Android. No se modificó la ISO acumulativa ni se creó una versión ficticia de optimización. Se necesita prueba A/B en entorno gráfico o grabación del usuario con velocidad además de FPS.

Referencias de configuración:
- https://www.ppsspp.org/docs/settings/recommended/
- https://www.ppsspp.org/docs/settings/system/
- https://www.ppsspp.org/docs/settings/graphics/
