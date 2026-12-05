# Disgaea 2 PORTABLE — Extracción japonesa
Repositorio de trabajo para el proyecto de traducción al español (ULJS00183). El texto se conserva en japonés original CP932, decodificado a UTF-8. Las etiquetas de hablante y los encabezados editoriales no constituyen texto nativo certificado.

## Archivos
- `script/DISGAEA2_Game_Script_JP_DLC.txt`: guion del juego base, modo de アクターレ y DLC japoneses.
- `script/DISGAEA2_System_JP_V3.txt`: catálogo estructurado complementario de sistema e interfaz.
- `script/candidates/`: candidatos de texto del sistema de la extracción inicial, conservados para revisión.

## Auditoría V3
- 67 786 ocurrencias base + 14 490 ocurrencias DLC (incluidas las cinco revisiones binarias): 82 276 verificadas contra bytes originales y CP932.
- 1 704 bloques distintos de diálogo recuperados, 1 704 presentes en el guion, sin bloques recuperados ausentes.
- 1 105 entradas de InProgramTxtDB en el juego base y en cada revisión DLC.
- 31 376 campos estructurados, 6 108 entradas no vacías conservadas en el catálogo por registro y variante; cero errores CP932 en esos campos.
- El guion y el catálogo estructurado se verificaron con hashes Git idénticos a los archivos locales.

## Tablas de correspondencias
- [Juego base y modo de アクターレ](mapping/DISGAEA2_section_map.csv): 1 000 registros del CSV original disponible, 130 etiquetas de sección y 18 archivos de conversación. 508 registros llevan la etiqueta provisional `EXTRA`.
- [DLC japoneses](mapping/DISGAEA2_DLC_section_map.csv): 120 registros de 14 secciones.
- Ambas tablas fueron verificadas fila por fila tras su publicación en GitHub; se conservan los valores originales, incluidos los ceros iniciales de `first_pack`. Se normalizaron únicamente la codificación UTF-8 con BOM y los finales de línea CRLF.

Campos: `section` identifica la sección editorial; `file` el archivo de origen; `event_id` el evento; `record` el registro; `offset` el desplazamiento original; `text_lines` la cantidad de líneas; `identical_occurrences` las ocurrencias idénticas; `first_pack` el primer paquete DLC en que se registró el bloque.

Las tablas son provisionales. El CSV del juego base recuperado contiene 1 000 registros y no demuestra por sí solo la cobertura de los 1 584 bloques distintos declarados en la extracción anterior. La clasificación de `EXTRA` y la reconciliación de los registros restantes requieren una auditoría adicional; no deben confundirse con una pérdida confirmada de diálogos.

## Límites y próximos pasos
No se certifica el 100 % de todos los textos del juego. La cobertura del 100 % se refiere a los bloques previamente extraídos. Quedan por resolver la interpretación completa de los comandos, 88 candidatos descartados por el filtro anterior, los campos de tablas aún no analizados, textos en imágenes y vídeos, atribución de interlocutores, condiciones de activación y correspondencia completa de escenas con la referencia inglesa. No se ha validado todo el juego en PPSSPP. No se incluyen ISO, ejecutables ni paquetes de DLC originales. Los candidatos no deben considerarse traducciones listas para insertar.

## ROM hacking e integración de los DLC (START_JP.LZS)
El [módulo de ingeniería inversa START JP](rom_hacking/start_jp/README.md) conserva el código, el parche experimental reproducible y el [manifiesto de validación de los 18 DLC y cinco variantes](rom_hacking/start_jp/validacion.json). Es el punto de partida obligatorio para la integración binaria tras finalizar la traducción editorial: no sustituir los START de los DLC por el de la ISO ni perder los datos exclusivos de cada variante. La prueba de HABIT.dat está validada estáticamente; la integración completa y la comprobación de persistencia del español en PPSSPP siguen pendientes. Consultar el procedimiento y los criterios de cierre del módulo antes de generar una versión final.


## V93-S01 — Consolidación de sistema (estática)

[Aplicador, resultados y reproducción](rom_hacking/v93_s01/README.md). Procesadas realmente 3.807/6.108 entradas de sistema en la variante experimental; modo predeterminado 2.702/6.108 con las 1.105 variables aisladas. Los 42 glifos V91-P02 coinciden por SHA-256; cinco variantes DLC y 18 EDAT se reconstruyen con campos divergentes conservados. Pruebas de título en PPSSPP detectaron etiquetas incorrectas: **no se declara certificación del motor ni 100 % de localización**. No se integraron deltas narrativos ni gráficos históricos en este lote. 


## V93-S02 — Corrección de compresión LZS

[Aplicador y QA](rom_hacking/v93_s02/README.md). La recompresión exacta de los seis START originales y las pruebas comparativas en PPSSPP corrigen la regresión de selección de cadenas V93-S01. Los 3.807 candidatos y 42 glifos se integran en la candidata completa; el título y la apertura de configuración se verificaron, con recortes/solapamientos de interfaz pendientes. Cinco variantes y 18 EDAT reconstruidos estáticamente. No se declara cierre integral ni validación de todos los menús.


## V93 — Recuperación y unificación de trabajos

[Índice central de recuperación](tools/recovery/README.md) · [Inventario verificable](tools/recovery/INVENTORY.json). Conserva la variante histórica del evento 101, el aplicador N01 exacto con sus deltas y QA, los informes PPSSPP S01/S02 y los diez paquetes gráficos ANM/DLC. N01 se reconstruyó nuevamente con hash idéntico desde los originales. Los trabajos históricos sin deltas recuperados y la fusión binaria gráfica/narrativa integral permanecen pendientes.


## V93-U01 — Integrador acumulativo experimental

[Integrador, pruebas y procedimiento](rom_hacking/v93_u01/README.md). Fusiona por miembros N01/S02 con ANM03–07 y DLC03 desde originales verificados, rechaza conflictos y conserva los recursos externos. Se verificaron los 18 EDAT japoneses y PARAM.PBP; la compilación completa permanece pendiente por el ZIP de ISO incompleto. No modifica el maestro ni certifica una nueva ISO.


## V93-U02 — Originales y recuperación exacta

[Informe y reproducción](rom_hacking/v93_u02/README.md) · [QA](rom_hacking/v93_u02/ORIGINALS_QA.json). ISO original completa verificada, 18 EDAT y PARAM.PBP exactos, seis START originales recompresos byte a byte y cinco TSV históricos regenerados localmente con hashes Git idénticos. Compilación acumulativa y PPSSPP pendientes por falta de acceso local al clon; el maestro permanece intacto.


## V93-U03 — Candidata parcial diagnóstica

[Informe y herramientas](rom_hacking/v93_u03/README.md) · [QA](rom_hacking/v93_u03/PARTIAL_QA.json). N01 narrativa (100 registros) y evento V92-P05 101 recuperados; FontB exacta, 18 EDAT parciales, compresión experimental y variante in-place. La candidata reubicada no supera la carga de partida en PPSSPP; no se declara N01+U01 completo. Sistema, resto de gráficos y revisión de interfaces pendientes.

## Formato obligatorio de entrega del parche

Todas las versiones para el usuario se distribuyen como un único ejecutable Windows autónomo (`.exe`), con interfaz gráfica en español, selección de archivos mediante el Explorador de Windows y verificación automática. No se exige instalar dependencias, ejecutar comandos ni utilizar archivos BAT. Véanse los [requisitos permanentes de distribución](AGENTS.md). Los ZIP y scripts de desarrollo no constituyen una entrega final.
