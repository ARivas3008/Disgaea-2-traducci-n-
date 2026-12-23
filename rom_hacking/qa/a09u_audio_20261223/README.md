# A09U — diagnóstico de combate sobre A09T (23/12/2026)

Estado: investigación reproducible; no es una nueva compilación del parche. No se sustituyen A09T ni sus DLC.

## Resultado de audio

- ISO A09T reconstruida desde el XDelta acumulativo; hash exacto en QA_TRACE.json.
- PPSSPP 1.20.4 SDL, guardado normal del proyecto (nivel 3162), mapa El refugio del huraño. Se alcanzó el panel base con la ISO original japonesa, A09T sin DLC y A09T con los 18 DLC reconstruidos desde A09M. En la última prueba el guardado cargó sin el aviso de DLC faltantes.
- JP y A09T solicitan las mismas pistas en la misma secuencia: 55 -> 46 -> 29 -> 25 -> 2. La inicialización del título se repite en las dos versiones; no equivale a dos pistas simultáneas.
- Las llamadas ATRAC observadas emplean exclusivamente el ID 2. En la tercera ejecución se añadieron puntos de registro en el camino de parada de la pista anterior (0x08826444) y salida de la espera de estado detenido (0x08826470). Se alcanzaron ambos durante la transición de pueblo a selección, selección a carga y carga a combate.
- El controlador nativo de A09T conserva las instrucciones de audio originales auditadas en A09T. No se agrega otra parada a ciegas: podría alterar las transiciones o silenciar música válida.
- **Límite**: el emulador silenció el proceso original secundario. En la tercera ejecución se aisló exclusivamente el identificador de instancia del host mediante un adaptador local; el audio de título y pueblo volvió a estar presente, pero la grabación PCM de combate tuvo huecos y no permitió una comparación acústica concluyente. La traza MIPS confirma la parada del canal conocido, pero no descarta una segunda fuente SFX/SAS, audio de emulator/estado rápido, u otro mapa. No se reproduce inequívocamente la superposición de canciones del usuario, ni se declara corregida.

## Tipografía / HUD

Reproducido en A09T, en el panel de combate: encabezado de pronóstico del Sol Oscuro recortado por el borde derecho; etiquetas de estado actual y siguiente chocan con el contenido. Panel original aproximadamente 104 px de ancho. La cadena del encabezado y la descripción se encuentran en START_JP.LZS/InProgramTxtDB.dat. Es necesario localizar el render del HUD y separar ancho, posiciones y métricas de las dos columnas, no cambiar sin más el máster ni las texturas manuales aprobadas. El defecto de caracteres variables junto a Adell de nivel 4 todavía no queda reproducido con el guardado disponible.

## Repetición

`trace_music.py` normaliza logs obtenidos privadamente en PPSSPP; usar los puntos de registro del diccionario LOGPOINTS y `logFormat` con `a0={a0} a1={a1} a2={a2} a3={a3} ra={ra}`. Mantener breakpoints en modo no bloqueante, log=true. El archivo JSON incluye la secuencia y las cantidades observadas, no los recursos originales. Para aislar la incidencia restante, repetir con un guardado normal inmediatamente anterior al mapa afectado y registrar configuración de PPSSPP, entrada/retorno y ambas pistas perceptibles. No se publican ISO, audios, EDAT, ejecutables del juego ni capturas.
