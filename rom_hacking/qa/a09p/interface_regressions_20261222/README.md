# QA transversal de interfaz y localización — evidencia 22/12/2026

Base documental: A09P acumulativa, máster V91-P03 (blob 8dcc32560219e8c4d3ff5291f1dcde363ea095e3). El usuario solicita que el control se aplique a toda la ISO y los 18 DLC, no solo a las pantallas notificadas.

**Estado:** correcciones editoriales acotadas, verificadas en memoria; utilidad preventiva y auditoría editorial ejecutadas. Las incidencias de renderizado, carteles narrativos y paginación requieren integración y comprobación en la versión jugable. No se ha creado ni modificado ningún parche, ISO, EDAT, textura o recurso de juego en este avance. No se publican las capturas privadas.

## 1. Tipificación de las evidencias

| ID | Evidencia | Origen | Tipo / estado | Criterio de solución |
|---|---|---|---|---|
| UI-01 | 1000035107 | ISO (sistema compartido) | Desbordamiento de nombres y colisión con columna NV en Asamblea; recorte de nombres | Medir avance real, ampliar lista, reservar retrato/indicador/columna numérica y margen; si supera el área disponible, asignar segunda línea y altura de fila. No truncar ni comprimir indiscriminadamente. |
| UI-02 | 1000035107 | ISO (sistema compartido) | Desbordamiento del menú Ordenar | El ancho del menú debe depender de la opción más ancha, dentro del lienzo; reservar margen del cursor y alinear opciones. |
| UI-03 | 1000035138 | ISO | Valores de resultados del Mundo de los Objetos colisionan con rótulos | Disponer etiquetas y valores en columnas, no por desplazamientos de la longitud japonesa. Proteger % y contador; ampliar panel o envolver etiquetas antes de dibujar valores. |
| UI-04 | 1000035116 | ISO (HUD compartido) | Número no explicado junto al nombre/clase del personaje | Comparar campo con original japonés y metadatos del HUD/formatos. No borrar un valor legítimo sin confirmar su significado. Probar otros personajes y magnitudes. |
| UI-05 | Reporte del usuario, sin fotograma de técnica ejecutada | ISO + DLC | Nombre de técnica excede el cartel de ejecución | Medir título real una vez resuelto, centrar marco y texto dinámicamente; reservar adornos/márgenes, usar dos líneas si necesario. Es un llamador distinto de la lista de técnicas. |
| TXT-01 | 1000035143 | DLC09 | Inglés duplicado en diálogo de Hanako | Quitar el fragmento inglés repetido; corrección exacta anotada en JSON. |
| TXT-02 | 1000035140 | ISO CM310 | Residuo inglés en línea de Tink | Reemplazar el término inglés por equivalente español conservando énfasis y sentido. |
| TXT-03 | 1000035110 | Origen por localizar | Cartel narrativo japonés (transición temporal) | Traducción propuesta: «Dos horas después…». Buscar canal de narración centrada fuera de TALK. |
| TXT-04 | 1000035111 y 1000035112 | Origen por localizar | La misma cartela narrativa japonesa en dos capturas | Traducción propuesta: «Gracias a la desesperada búsqueda de sus compañeros, encontraron a Adell sano y salvo, llorando desconsoladamente en la cama de su habitación…». Mantener centrado y temporalidad. |
| TXT-05 | 1000035115 | Probable DLC, escena sin identificar inequívocamente | Énfasis con interrogación/exclamación y vocal repetida | Revisar legibilidad de diacríticos, puntuación emparejada y contexto; no recortar una reacción expresiva por mera longitud. Hay 8 registros con reacción similar, no 8 errores confirmados. |
| TXT-06 | 1000035117 y reporte del usuario | ISO + DLC | Paginación y composición | La captura muestra tres líneas usadas; no demuestra por sí sola un salto innecesario. Revisar páginas consecutivas, reutilizar segunda/tercera línea, conservar acciones y pausas semánticas. |
| TERM-01 | Reporte del usuario | ISO + DLC | Concordancia Tiburón | A09P ya registra la norma y 6 referencias activas, además de habilidad DLC. Verificar en ejecución la escena del usuario. No inferir un rótulo ausente en original ni confundir Samed. |
| AUD-01 | Incidencia anterior | ISO + DLC | Posible música duplicada en entrada/salida de combate | Mantener abierta; ver QA_AUDIO_COMBATE.md en a09o, independiente de geometría. |

Las dos cartelas japonesas no aparecen mediante búsqueda literal (ni fragmentos distintivos) en las 7.812 entradas JP/ES. No se atribuye todavía a un archivo concreto ni se declara cobertura completa del máster.

## 2. Claves localizadas

- Asamblea: `base/senator.dat`, campo 0, registros 3, 14, 16, 22 y 23. El inventario contiene nombres completos; el truncamiento de oportunista y Shichiro observado debe corregirse en el dibujante, no enmascararse abreviando todos los nombres. Se examinaron los 64 nombres.
- Ordenar: `base/InProgramTxtDB.dat`, registro 604, campo 0.
- Resultados: `base/InProgramTxtDB.dat`, registros 84–91, campo 0. El contador de subidas usa el formato `%d veces` (registro 88); conservar la variable y medir la cadena ya formateada. La última etiqueta corresponde al registro 91.
- Clase del personaje: `base/char.dat` 0 campo 1, y `base/InProgramTxtDB.dat` 864 campo 0. Esto identifica los textos, NO el origen del número del HUD.
- Inglés confirmado en `DLC09/1465/talk00.dat/1716` y `CM310/2002243/talk01_jp.dat/553`. Otras cuatro claves de tutorial contienen COUNTER/NEXT en ISO y Axel; sustituir por las siglas ya aprobadas CONTRA y SIG. Ver JSON editorial.
- Tiburón: `talk04_jp.dat` registro 940 (4 filas de banco), `talk05_jp.dat` 938 y `talk07_jp.dat` 938. A09P incluye guard específico y 18 EDAT/5 variantes. No constituye prueba nueva de ejecución.

## 3. Barrido editorial real
Se examinaron 7.812 registros: 7.557 de base y 255 específicos DLC (1.704 narrativos, 6.108 de sistema). Los 255 del máster no representan todas las copias físicas en 18 EDAT.

| Familia | Registros | Candidatos por longitud |
|---|---:|---:|
| Senadores ISO | 64 | 12 |
| Técnicas ISO | 372 | 101 |
| Técnicas DLC | 45 | 5 |
| Objetos ISO | 608 | 121 |
| Objetos DLC | 6 | 0 |
| Clases ISO | 500 | 28 |
| Clases DLC | 8 | 0 |
| **Total candidatos de anchura** | | **267** |

Son umbrales de caracteres para priorizar inspección, **no píxeles reales ni defectos confirmados**. La medida final debe usar la tabla real de avances y pares, después de resolver marcadores, variables y escala. Se detectaron seis claves con palabras inglesas por un patrón acotado, y una secuencia japonesa de prueba (DB 258, MARCADOR_CONSERVADO) que no debe traducirse automáticamente hasta determinar si se muestra. No se detectaron campos ES vacíos con JP no vacío ni diferencias en las directivas printf reconocidas por el cribado. Esto no certifica todos los formatos.

Las ocho sustituciones exactas en seis registros editoriales (incluido DLC) se validaron sobre una copia en memoria con clave completa, offset y una única coincidencia por operación. El detector definido pasó de seis coincidencias a cero manteniendo el inventario; no se reescribió ni exportó el máster. Las cartelas japonesas, que no se pudieron localizar en este inventario, permanecen pendientes de identificación. 

## 4. Contrato general de geometría y diálogo

`layout_contract.mjs` es una utilidad de referencia de solo cálculo, no una modificación del motor. Usa funciones de medición suministradas por el llamador (kerning y avances reales) y no una longitud fija. Devuelve un ancho calculado, líneas completas y escala horizontal 1; si no cabe, devuelve relayout_required y no trunca. `auditGeometry` verifica salida de panel, intersecciones de etiquetas y zonas protegidas (por ejemplo NV, contadores, iconos y porcentajes).

Para listas anchas: medir todos los nombres del conjunto, calcular un marco común limitado por la pantalla de 480×272, fijar la columna numérica al margen derecho con anchura suficiente para el máximo representable, luego desplazar o reordenar paneles contiguos. Si la anchura máxima no permite el título, envolver en filas de altura adaptativa; conservar legibilidad. Para carteles de ejecución: medir título renderizado y adornos; centrar texto en su marco; no reutilizar sin verificar presupuestos de listas estrechas. Para resultados y HUD: medir cada valor formateado; no alterar por texto el valor ni su origen. Para DLC aplicar el contrato a todas las variantes efectivas, incluyendo recursos heredados.

`planPages` agrupa cortes marcados explícitamente como layout (misma escena, interlocutor, retrato, tipo de ventana y contexto vocal, sin controles opacos). Ajusta por palabras y crea página nueva solo si excede el límite de filas permitido. Rechaza una palabra que no puede caber, los controles desconocidos y cambios de contexto sin clasificación. No transforma pausas, acciones de cámara, audio ni opciones. Conservar saltos semánticos. No asumir tres líneas si la ventana concreta dispone de menos.

## 5. Comprobaciones y bloqueo de publicación

Ejecutar desde este directorio:
    node test_layout.mjs
    node audit_master.mjs ../../../../script/master/GAME_SCRIPT_MASTER.json CORRECCIONES_EDITORIALES.json

Diez pruebas sintéticas del contrato pasaron: ampliación sin comprimir, reserva de valores, no truncar, detectar salida y colisión, agrupación segura, respetar semántica/voz, proteger controles opacos, no cortar palabras, avance variable y no agrupar voz sin evidencia. Se publica el inventario de claves/contadores (QA_INVENTARIO.json), no material del juego.

No cerrar el ticket por esta auditoría. Criterios de aceptación para una versión verificable: 0 colisiones o recortes reales en paneles, 0 residuos JP/EN no autorizados en pantalla, nombres compatibles con el máster, ninguna página evitable en las secuencias probadas, variables y controles preservados, ausencia de regresiones en ISO y 18 DLC, arranque limpio y confirmación de rutas en PPSSPP. No publicar una ROM o un parche basado únicamente en este resultado ni alterar las imágenes manuales aprobadas.
