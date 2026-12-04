# V80 — Auditoría nominal de las seis categorías

## Cobertura y alcance
Base V79. Inventario de nombres de todas las filas recuperadas de char.dat, zukan.dat, magic.dat, mitem.dat y dungeon.dat, incluyendo los campos no vacíos DLC disponibles. No se equiparan las filas de char.dat con personajes únicos: incluyen unidades, NPC, objetos interactivos y clases. 2313 campos nominales y 1741 grupos categoría+cadenas JP, más 54 reglas centrales V79 (1795 entradas del catálogo). No se deduplican categorías entre sí. 1704/1704 bloques JP/ES emparejados. 6108/6108 campos de sistema leídos y comparados.

| Categoría | Campos nominales | Grupos JP por categoría |
|---|---:|---:|
| Personajes y unidades | 507 | 246 |
| Clases y rangos (incluye cabeceras zukan) | 547 | 385 |
| Habilidades y hechizos | 417 | 385 |
| Armas y objetos | 614 | 583 |
| Mapas y escenarios | 228 | 142 |
| Central | — | 54 reglas |
| Total | 2313 | 1795 |

En cada categoría nominal, cero grupos con más de una traducción literal para la misma cadena JP (sin afirmar identidad entre homónimos ni revisar aquí las intenciones de autor). Se preservan las 17 variantes contextuales V79 fuera de este criterio. El inventario y catálogo se generaron al cierre del primer lote V80; sus recuentos léxicos son una instantánea anterior a la corrección de las citas y subcadenas, no una medición final semántica. Los nombres del inventario no cambian en la segunda pasada.

## Cambios
59 cambios adicionales sobre V79: 38 campos de sistema y 21 líneas narrativas. Acumulado de V77, V79 y V80: 247 operaciones editoriales registradas, no 247 claves necesariamente distintas. Se armonizaron Domadora de monstruos y Espadachina mágica en HABIT y darksun1; Pringer X: Trueno en char, magic, logro y narrativa; Chroma, Nijiranger rojo, Kurtis de serie y Jefe intermedio; Danza de la Ventisca Furiosa, Makai Wars, Manual secreto de Magichange, Yeso de velocidad mejorado, Guantes de pacotilla, Nekomata, Títere articulado, Emperador de las llamas en textos de especie, Tribunal Demoníaco y Héroe de la Tierra. Se distinguió el rango Luchador de la clase Guerrero; Calavera roja de la clase Mago calavera; Curandera de la clase Sanadora. Se conserva Rozy como apodo de ロザリー, Rozalin para ロザリンド, sin sustituir etiquetas de hablantes.
 
## Candidatos examinados
18 pares categoría/término/evento de cita japonesa exacta con divergencia léxica inicial; todos recibieron decisión individual: corrección o variante contextual/plural. 177 candidatos de subcadena en sistema: 14 filas corregidas (13 campos únicos, un candidato duplicado por categoría), 46 falsos positivos por homónimo/fragmento/marcador, 7 concatenaciones, 27 variantes semánticas y 83 variantes gramaticales. Esto cubre los candidatos generados por este método (coincidencia literal, prioriza términos largos), no todas las menciones semánticas o referencias implícitas. Se preservan la tienda/Comerciante general, los plurales, las abreviaciones y otras variaciones justificadas. Los informes de candidatos iniciales se mantienen como trazabilidad; los archivos RESOLUCION contienen el resultado.
 
## QA final
- A1: 2261 registros, 12 cambios, blob 58795c31984bb477d6057a43e242ecdf3825ad13
- A2: 1292 registros, 15 cambios, blob 8a8ffbd6abd8ab4aa5d130256d79a18bc8d4af2a
- B: 1450 registros, 4 cambios, blob e716bdc0a7086a365962e76ef708c11c4a7ff7e6
- C: 1105 registros, 7 cambios, blob ea8f8d5de61413ba84ae500c1bbfc3a4b3ab8c12
- Guion: 1704 cabeceras idénticas, blob edb64fb2442eba9f2bd92d07537738c842140d91; 21 cambios de línea, mismo número de líneas.
- Se releyeron desde main todos los consolidados y deltas; solo cambió la columna ES o línea autorizada. Se verificaron por fila/por línea las secuencias ￥ ＄ ＃ § ㍉ ω ξ 〃 Д ж π ε Ξ Э ☆ △ ○ × y formatos printf reconocidos. No se modificaron claves, offsets, campos JP, estados de origen ni otros metadatos.
- Cero grupos nominales con traducciones literales divergentes dentro de una categoría (1741 grupos verificados).
 
## Límites
100 % de inventario nominal disponible y de resolución de las 195 alertas de los dos métodos acotados, no de unificación semántica universal. No se verificaron nombres ocultos en imágenes, audio, ejecutable ni datos aún no recuperados; tampoco toda referencia por sinónimo, fragmento no citado o traducción previa española. La elección editorial de Pringer, Chroma y otras formas es reversible. El resto de referencias culturales V78 permanece abierto. No se alteró la ISO, EDAT, archivos JP, ni se ejecutó PPSSPP: faltan capacidad de campo, fuente, codificación, activación y comprobación visual. No se certifica 100 % de traducción o integración.
