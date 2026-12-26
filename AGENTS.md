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

## Invariante de no regresión del selector de creación A09AJ (2026-12-26)

- Alcance aclarado por el usuario: exclusivamente las clases de la pantalla de selección para crear personajes, por semejanza con el caso zombi. No extender a NPC, jefes, Geopaneles u otras pantallas el límite provisional de esta ruta.
- Antes de certificar el selector de una candidata acumulativa ejecutar `rom_hacking/a09aj_preventive_audit/audit_creation_selector.py` sobre la ISO JP original y la candidata completa; guardar inventario y QA. El control verifica la ruta del ejecutable, identidad de 234 rangos de 39 familias y los 117 campos de ayuda asociados por ID nativo, incluyendo tokens, terminación NUL y relleno. Si cambia el perfil del ejecutable, verificar la ruta y adaptar el control con evidencia. El script audit_charhelp.py general se conserva como diagnóstico histórico, no como criterio de bloqueo fuera de este selector.
- Criterio conservador: 56 bytes codificados sin NUL (57 con NUL), valor de recuperación del caso zombi; no equivale al límite certificado del motor. Un FAIL de este control exige evaluar el riesgo del selector antes de certificarlo; no equivale a fallo de renderizado reproducido. No truncar automáticamente, modificar los sprites ni cambiar traducciones aprobadas como sustituto. Mantener semántica, controles y textos aprobados.
- Pruebas dinámicas pendientes en PPSSPP: navegación repetida y consecutiva entre las clases del selector, vecinas del zombi y candidatas de alta prioridad, cambio de rango si está disponible, reapertura del selector, arranque frío y carga normal; repetir con DLC activos cuando afecten la ruta. La tercera línea del ID 2030 (registro 59, campo 2) es control obligatorio. Una prueba estática satisfactoria no certifica el motor.
- A09AJ comparada con A09AI: la única diferencia entre las 117 descripciones del selector es el campo del zombi (66 -> 56 bytes). La auditoría acotada A09AJ señala 28 líneas de 21 familias por encima de 56; siete líneas de seis familias alcanzan 66 bytes o más. Son similitudes de riesgo, no errores reproducidos. Ver [informe específico](rom_hacking/a09aj_preventive_audit/creation_selector_scope.md).
- El usuario aceptó las decisiones lingüísticas de la auditoría pragmática TALK. Conservarlas por clave y respetar su condición de corrección, mejora, opción, pendiente o texto conservado. No aplicar reemplazos globales ni convertir candidatos sin revisión en errores. Cotejar contexto, intención, voz, variantes, y copias binarias antes de una reinserción; no confundir aprobación editorial con integración técnica.
