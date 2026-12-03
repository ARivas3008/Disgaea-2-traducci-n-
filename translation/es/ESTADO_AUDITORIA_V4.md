# Auditoría global V4 — estado de trabajo
Fecha: 2026-12-02 (Perú).

## Correspondencias
Fuente JP: blob 432745937bc609b6cb23f56b2adc2e2eda58ac2f. Guion ES tras revisión inicial: blob 21113f0e0978d499ca24e73f6937bb3cc099675b.
- 1.704 claves compuestas únicas en cada guion; ninguna ausente, duplicada o fuera de orden.
- 154 secciones editoriales, 141 con registros. 1.584 registros base/PSP y 120 DLC.
- 584 registros ausentes del mapa original de 1.120 filas; todos estaban en EXTRA del guion. El mapa V4 registra los 1.704, sin inventar escena o hablante.
- 1.092 registros EXTRA pendientes de clasificación contextual. Las 39 diferencias de sección del mapa previo son PSP1–PSP4 frente a PSP consolidado; no implican un error de contenido. Se preservan ambos niveles.
- La auditoría TSV anterior coincide con los 1.704 registros (sección y línea JP); mantiene 144 alertas no concluyentes. Cero diferencias de cantidad para ＃＄§㍉￥π por bloque en la revisión inicial; esto no demuestra igualdad de orden, comandos o comportamiento binario.
- Mapa: [V4](../../mapping/DISGAEA2_correspondencias_globales_V4.tsv).

## Revisión editorial
Se cotejaron los eventos 101, 102, 115 y 103 (líneas JP 174–553). Se aplicaron ocho cambios en el guion consolidado, manteniendo las claves y líneas de encabezados. [Registro de decisiones](revision/REVISION_001.md). No se completó todavía un lote de 5.000 líneas ni la revisión independiente del conjunto.

## Terminología y sistema
Se tradujeron editorialmente los 125 campos de HABIT.dat, de los 6.108 campos estructurados no vacíos del catálogo V3. [Tabla](system/HABIT_ES_V1.tsv). Todos son candidatos, especialmente nombres de clases y personajes, pendientes de cotejo con sus tablas y el parche existente. La terminología documentada en CRITERIOS_Y_GLOSARIO.md sigue provisional. Las grafías, longitud de campos y codificación deben comprobarse antes de insertar.

## Estado de los siete apartados
| Apartado | Estado |
|---|---|
| Auditoría global | Estructural completa para inventario de diálogo; clasificación de EXTRA, secciones sin bloque y condiciones de activación pendientes |
| Revisión filológica y literaria | Iniciada: 4 eventos, 8 cambios |
| Uniformización de terminología | Parcial: criterios existentes y HABIT, sin cierre global |
| Comparación con traducción española existente | Cotejo con guion editorial iniciado; parche español ejecutable no comprobado |
| Recursos textuales y gráficos | 125/6.108 campos de sistema con candidatos; gráficos, vídeo y otros candidatos pendientes |
| Reinserción | Pendiente: no se produjo un parche binario |
| Validación PPSSPP | Pendiente: no se ejecutó emulador |

## Criterios de aceptación técnica
Reconciliar recursos con el binario de destino y sus variantes, determinar tablas de punteros, tamaños y comandos reales, codificación y fuente de caracteres españoles. Reinsertar por recurso y verificar ida y vuelta de registros y controles; probar en PPSSPP inicio, carga, capítulos, tutoriales, interfaces, ramas, finales y DLC, con evidencia de cada prueba. No equiparar cobertura editorial con cobertura binaria.

## Limitaciones
Los archivos binarios originales/ parche no se pudieron abrir en el entorno de ejecución de esta sesión; no se ha verificado aquí la compatibilidad de ULJS00183 con los datos de destino ni la presencia de todos los textos del juego. El game script inglés de 2008 es una referencia narrativa parcial, no una extracción exhaustiva de PSP.
