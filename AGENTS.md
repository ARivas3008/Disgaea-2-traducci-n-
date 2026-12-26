# Requisitos permanentes de distribución del parche (Windows)

Aplicables a todas las versiones entregadas al usuario, incluidas candidatas y versiones definitivas.

- Entregar un único ejecutable autónomo `.exe` para Windows con los deltas y recursos necesarios integrados. No exigir Python, Java, .NET instalado por separado, bibliotecas, comandos, terminal, scripts BAT, descargas adicionales ni extracción manual de archivos auxiliares. No requerir privilegios de administrador.
- Interfaz gráfica en español; selector nativo de archivos mediante el Explorador de Windows para elegir la ISO japonesa original ULJS00183 y, cuando corresponda, los DLC originales. Selector nativo de destino o destino predeterminado junto a la ISO, con nombre nuevo y sin sobrescribir originales. Un botón Aplicar parche; detección y validación automática de versión, tamaño y SHA-256 de los archivos. No solicitar datos técnicos ni pasos de configuración al usuario.
- Mostrar versión, alcance real, progreso de aplicación y verificación, resultado y errores comprensibles. Conservar los originales; gestionar archivos temporales y evitar publicar salidas incompletas. Verificar hashes de destino y distinguir claramente una candidata parcial de una versión integral.
- La única intervención necesaria del usuario es seleccionar los archivos originales y, si lo desea, la ubicación de salida, y pulsar Aplicar. No incluir ISO ni DLC comerciales originales.
- V90-P09 es la referencia editorial definitiva. Mantener la terminología gráfica de Axel y los créditos sin cambios conforme a la decisión del usuario.
- Antes de declarar una entrega lista, comprobar el ejecutable autónomo y su interfaz en Windows (o entorno Windows compatible), selección de archivos, rechazo de originales incompatibles, aplicación y validación final, sin dependencias externas. Los scripts internos y ZIP de desarrollo no sustituyen al ejecutable de distribución. Informar las pruebas que no se hayan podido realizar.
- Los DLC son siempre opcionales: permitir aplicar el parche a la ISO base sin seleccionarlos. Si una versión no incluye deltas DLC, indicarlo en la interfaz y no solicitar esos archivos; cuando estén disponibles, ofrecer selección independiente y voluntaria.

## Invariante permanente: distribución proporcional de diálogos (V94-RC05)

Decisión del usuario (2026-12-06): la corrección del espacio horizontal es obligatoria y acumulativa en cada parche posterior, no una opción ni un ajuste manual.

- Mantener el tamaño de la fuente, las correcciones tipográficas de RC04 y el texto editorial V90-P09. Empaquetar palabras completas por avance real en píxeles del renderer y por capacidad nativa comprobada de bytes (incluido NUL); no imponer el antiguo límite artificial de 27 caracteres. No introducir saltos prematuros cuando la palabra siguiente cabe en ambos límites. Aprovechar hasta las tres filas nativas antes de una nueva página; sin espacios finales ni pérdidas editoriales.
- Conservar el renderizador proporcional y FontB corregida integrados en los recursos/ejecutable distribuidos. No certificar una versión que requiera un hook temporal, trucos, configuraciones manuales o modificaciones externas de PPSSPP. Verificar arranque limpio, cierre y reapertura de la ISO, carga de partida y continuidad de páginas, sin accesos inválidos.
- La validación de cada perfil de cuadro (ancho, filas, capacidad en bytes, controles) debe preceder a la ampliación del límite; la capacidad física libre de una ISO no demuestra capacidad de memoria del motor. Los perfiles de 272/81 y 340/101 de RC05 son diagnósticos, NO límites certificados.
- Toda compilación de distribución debe superar pruebas de no regresión del diálogo de Adell del evento 101, y auditoría de todas las filas modificadas: conservación de palabras, métricas compatibles con la fuente y renderer, ningún salto prematuro, controles originales, retrato y hablante, y ningún truncamiento/desbordamiento. Registrar hashes y evidencias dinámicas. Si falla o falta alguna prueba, bloquear la distribución; no degradar silenciosamente a 27 caracteres ni dar por certificada una simulación.
- Referencia técnica y primera reinserción fija: `rom_hacking/v94_rc05/persistent_layout.py` y `QA_STATIC.json`. Diagnóstico de tres grupos, no traducción integral ni versión lista para jugar.

### Aprobación visual RC05 Beta 02 (2026-12-06)

El usuario aprueba la lógica demostrada en el diálogo de Mamá: conservar renderizador nativo persistente, FontB RC04, paginación por píxeles (perfil de prueba 340 px / 101 bytes incluido NUL / 3 filas, paso de 112 bytes). No volver a 27 caracteres ni modificar el tamaño de la fuente. La aprobación visual no sustituye la auditoría global de almacenamiento. Los cuadros con nombre propio no necesitan una raya editorial de apertura: aplicar la corrección específica RC06 de Adell mediante `rom_hacking/v94_rc06/EDITORIAL_OVERRIDE.json`; no eliminar guiones legítimos. Preservar el maestro V90-P09 histórico y aplicar su corrección aprobada de forma acumulativa. Auditar por separado texto, nombres de interlocutor, interfaz y DLC, y no equiparar traducción editorial a reinserción efectiva.

### Prioridad de reinserción narrativa (aclaración del usuario)

La observación de japonés pendiente se refiere al guion narrativo, no a los nombres de interlocutor. Priorizar los 1584 bloques del juego base y después los 120 de DLC opcionales, recuperar los avances binarios históricos y reinsertar el maestro V90-P09 más la corrección aprobada RC06 con la lógica proporcional RC05. Mantener un inventario por clave maestra y por grupos nativos; solo marcar integrado tras comprobar los bytes de la candidata acumulativa, y probado tras ejecución. Los rótulos de hablante se investigarán por separado como posibles recursos gráficos: extraer la referencia de la edición inglesa aportada, comprobar formato y correspondencia, adaptar al español conservando estilo nativo; no asumir que son texto ni que son imágenes sin inspección. No bloquear la reinserción narrativa por esta tarea gráfica.

### Punto de recuperación canónico V94

Iniciar toda nueva integración desde `BASE_CANONICA.md` y `rom_hacking/v94_canonical/QA_CANONICAL.json`. Conservar el maestro completo, todas las fuentes históricas, los 21 bloques del checkpoint RC07 reproducible y la integración masiva experimental de 910 bloques. No confundir compilación estática con ejecución ni reemplazar RC07 por la candidata que falla por memoria. Los 18 EDAT y PARAM.PBP japoneses están verificados; sus 120 bloques requieren compilación. Las futuras candidatas deben conservar el perfil aprobado y actualizar el inventario individual sin regresiones. Canónica significa base de desarrollo, no autorización de distribución.

### Continuidad RC08

Conservar la base canónica original y continuar desde `rom_hacking/v94_rc08/README.md`: banco en disco, 910 bloques conservados y 1035/1704 estáticos. No volver al banco residente masivo. Los 669 pendientes y DLC requieren reinserción/QA. Mantener métricas y fuente aprobadas.

### Continuidad RC09: sustitución por intervención

Usar `rom_hacking/v94_rc09/runtime_overlay.py` como modelo de referencia del despacho por identidad del registro y cursor exacto. Los 33 planes de referencia y 248 enlaces de controles no son integración nativa; no incrementar la cobertura de 1035 hasta instalar y probar el hook MIPS y validar sus resultados. Conservar bytes opacos, acciones de menú, paginación proporcional, banco en disco y maestro completo. Mantener la rama canónica original intacta.


## Publicación y recuperación obligatorias de cada parcheador acumulativo

Instrucción permanente del usuario (2026-12-09): cada petición de parcheador implica una nueva compilación acumulativa autónoma, siguiendo la interfaz y el flujo de RC11T. No entregar un actualizador incremental como sustituto.

- Antes de modificar nada, recuperar la última versión acumulativa auténtica desde GitHub, comprobar su SHA-256, su manifiesto y sus recursos de compilación. No reiniciar desde una base anterior ni perder cambios aprobados.
- Cada entrega debe incluir un único EXE Windows x64 autónomo, que tome la ISO japonesa original y, opcionalmente, los 18 DLC originales, sin dependencias ni pasos adicionales.
- Publicar el código fuente y las instrucciones reproducibles en GitHub. Conservar el EXE de cada versión mediante una release versionada (marcar prerelease si es candidata) y los recursos de compilación necesarios para recuperar el mismo acumulado: manifiestos, deltas propios y hashes, o un procedimiento de reconstrucción verificado a partir de originales aportados por el usuario. No publicar ISO, EDAT originales ni otros recursos comerciales completos. Respetar permisos y licencias; si un recurso no puede publicarse, conservar una ruta de recuperación autorizada y documentada.
- Registrar SHA-256 y tamaño del EXE, commit de origen, inventario de recursos, resultados de compilación y pruebas, y enlace de descarga permanente. Comprobar que el archivo publicado es descargable y coincide con el hash local antes de declarar una entrega completada. No usar un artefacto temporal de Actions como única copia de recuperación.
- Mantener todas las versiones anteriores recuperables. Actualizar el índice de versiones y el estado de la última compilación acumulativa al publicar cada nueva candidata. No mover una etiqueta o sustituir una release histórica.
- Si faltan recursos, no se puede recuperar el acumulado o no se puede publicar el binario, indicar el bloqueo concreto y no fingir una compilación ni una publicación. Si faltan pruebas de ejecución, distinguir compilación experimental de release definitiva y respetar los requisitos de QA anteriores.

## Invariante de no regresión de entidades A09AJ (2026-12-26)

- Antes de una nueva candidata acumulativa, ejecutar el guard de solo lectura `rom_hacking/a09aj_preventive_audit/audit_charhelp.py` sobre la ISO JP original y la candidata completa, guardando inventario y QA. La prueba recorre todos los campos de `charhelp.dat`, incluidas las referencias compartidas a texto extendido, y exige NUL y rellenos válidos. El perfil conocido de banco es el de A09AJ; no usarlo ciegamente si cambia el formato.
- Cuarentena provisional de 56 bytes codificados por descripción (57 con NUL). No equivale a límite certificado: bloquear distribución cuando el guard detecte descripciones mayores, punteros incoherentes o perfil desconocido, hasta confirmar la capacidad real del consumidor y adaptar el guard con evidencia. No truncar automáticamente, reducir la fuente ni modificar sprites como sustituto. Mantener semántica, controles y textos aprobados.
- Toda modificación de esta ruta requiere pruebas de frontera y de navegación consecutiva en PPSSPP con las clases vecinas, creación de personajes, Asamblea Oscura y variantes DLC activas, arranque frío y carga de partida normal. El caso 59/2 (zombi) es control obligatorio. Una prueba estática satisfactoria no certifica el motor.
- Los resultados de la auditoría pragmática TALK se conservan como candidatos y decisiones por clave, separados del maestro y de la reinserción. No aplicar reemplazos globales de modismos ni marcar una coincidencia automatizada como error confirmado. Cotejar contexto, intención, voz, variantes y todas las copias binarias antes de integrar cambios aprobados.
- Estado de partida: A09AJ reconstruida y verificada por hash; el guard devuelve FAIL (88 líneas sobre el umbral, no 88 fallos reproducidos). Revisar [informe y procedimientos](rom_hacking/a09aj_preventive_audit/README.md). No se autoriza distribución nueva mientras falten corrección y pruebas.
