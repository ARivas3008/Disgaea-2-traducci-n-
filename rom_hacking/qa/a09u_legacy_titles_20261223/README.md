# A09U — migración visual de títulos en partidas antiguas

Dos estados PPSSPP aportados por el usuario: slot 0 (pueblo), slot 1 (batalla). Se descomprimieron localmente y se confirmó que guardaron código A09O. PPSSPP 1.20.4 no acepta SaveStart v6; se descargó y verificó el AppImage oficial 2.0.1. No se modificaron los estados originales.

## Adell: corrección comprobada

El campo de título en el personaje de nivel 10 contiene exactamente 19 bytes, sin terminador. El byte siguiente es un dato del personaje, y la pantalla de elección de personaje de la Asamblea muestra un signo variable tras el título (capturado `!`). Se pudo reproducir tanto en A09O como en A09T cargado desde un guardado normal recién creado a partir del slot 0. La causa de que A09T no baste es que el guardado normal conserva el campo antiguo, no la tabla de personaje recién traducida.

Prueba reversible: al aplicar el marcador existente de A09T a los 19 bytes de la ficha en memoria, el título se muestra correctamente. Luego se restauró el campo original y se probó el hook nativo: el título se muestra completo sin tocar el dato adyacente. Finalmente se arrancó **la ISO A09U reconstruida desde el XDelta acumulativo**, se cargó la partida normal original sin modificar su DATA.BIN y se entró a la Asamblea; tanto Adell como Rozy y la ficha de la lista de propuestas se ven correctamente. Verificada la carga exacta del código nuevo en RAM y la persistencia del campo original y byte adyacente. La prueba de carga normal omite DLC por falta de instalación en el perfil de QA, no se modifica el guardado original ni los DLC.

El wrapper de título de las tres llamadas identificadas (mismo offset de campo 0x3bd) recibe una protección de longitud y una tabla derivada de 53 prefijos únicos de los títulos largos ya existentes en A09T. Para texto anterior a la migración se usa la referencia de banco existente; texto corto y marcadores existentes conservan la ruta original; texto desconocido sin terminador se copia acotadamente a la pila, sin leer fuera de 19 bytes, y no se deja un byte inicial multibyte huérfano. No se escribe en fichas, estadísticas, guardados ni recursos gráficos. La nueva sección ejecutable se aloja en espacio nulo no utilizado, fuera del rango de índices de banco admitido; estructura de ISO y tamaño del EBOOT preservados. Tests de ejecución de la rutina MIPS aislada: 53 prefijos, texto corto, marcador previo, campo sin terminador, multibyte incompleto/completo.

## Audio

Slot 1: se abrió el estado exacto en A09O, PPSSPP 2.0.1 en instancia aislada, salida SDL PCM a 44.1 kHz. 692 tramas ATRAC válidas pendientes coinciden byte a byte con una sola pista del banco original. En 20 ventanas no silentes (1024 muestras) comparadas contra la pista original decodificada localmente, 16 tienen correlación redondeada 1.0000, y 19 >= 0.96. No se demuestra solapamiento de canciones en esta reproducción; la primera ventana es de inicio y las demás incluyen huecos de la ejecución sin pantalla. No se ha modificado audio ni se afirma que la incidencia reportada esté resuelta. Slot 0: 592 tramas pendientes de una sola pista, sin discrepancias. Se conservan únicamente métricas, hashes y datos de diagnóstico, no estados/PCM/capturas del juego.

## Asamblea Oscura

En A09O se constató también recorte horizontal del cartel de propuesta ("Bajar precios en tiendas"). En A09U la ficha de Adell se muestra correctamente dentro de la Asamblea, pero el cartel de la propuesta conserva el recorte. En la votación de A09U se comprobó el veredicto aprobado: el gráfico presenta una separación interna entre B y A (APROB ADO), igual al síntoma reportado. Queda investigar ambos problemas de ancho y dibujo; no se han modificado los gráficos manuales.

## Reproducción

Copiar `probe.py` de `rom_hacking/qa/a09q_partial_20261222/` y `vcdiff.py` de `rom_hacking/a09h/` al directorio de estos scripts, desde el repositorio del proyecto. El usuario debe proporcionar su ISO JP original y el XDelta A09T exactos (SHA256 en QA_A09U.json). Ejecutar `python fix_legacy_titles.py` con EBOOT A09T extraído localmente, `python test_legacy_titles.py`, `python compose_a09u.py source.iso A09T.xdelta SALIDA.xdelta`. `analyze_states.py` requiere Python zstandard y los dos `.ppst` originales del usuario. No se comparte la ISO, EBOOT, estados, PCM ni recursos originales. El XDelta se verifica reconstruyendo por separado toda la ISO y comparando el hash. A09U sólo altera el ejecutable: DLC A09T siguen siendo los vigentes.
