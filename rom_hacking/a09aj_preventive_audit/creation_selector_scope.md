# A09AJ — comprobación específica del selector de creación de personajes

Alcance aclarado por el usuario: comparar únicamente las clases del selector de creación con el caso del zombi. No extender este criterio a jefes, personajes de historia, NPC, efectos Geo ni otras pantallas. La auditoría lingüística previa queda aceptada como decisión editorial, sin alterar el maestro ni convertir las opciones o referencias pendientes en correcciones automáticas.

## Evidencia de la ruta del selector

- Base: ISO japonesa ULJS00183 original y acumulativas A09AI/A09AJ reconstruidas y verificadas por hash. Se inspeccionaron los datos reales.
- El consumidor del ejecutable llama desde el offset ELF 0x13033C a la búsqueda 0xF0BA0 con el identificador familiar de char.dat (+0x54). La búsqueda compara ese ID con el de charhelp.dat (+0x96) y recorre registros de 152 bytes. Los tres campos de ayuda consumidos comienzan en +0x00, +0x32 y +0x64. Por tanto, no se usa una lista arbitraria de nombres ni se presupone que todos los 163 registros de ayuda correspondan al selector.
- El catálogo original contiene 39 familias genéricas de seis rangos, identificadas por seis IDs consecutivos y el ID familiar compartido. Los 234 rangos preservan sus identificadores nativos y de animación en A09AJ. Cada familia tiene un único registro de ayuda asociado. Son 117 campos reales, de los cuales 61 son referencias al banco extendido. La lista es el catálogo estático, no una certificación de desbloqueo dinámico.
- El script valida los perfiles binarios, los identificadores, la asociación de ayuda por ID, el NUL, el relleno y el texto resuelto de cada token de las familias del selector. No modifica recursos. Cinco huellas de la ruta del ejecutable impiden aplicar este perfil ciegamente a una implementación distinta.

## Resultados

| Indicador | A09AI | A09AJ |
|---|---:|---:|
| Familias de clases | 39 | 39 |
| Rangos comprobados | 234 | 234 |
| Campos de ayuda | 117 | 117 |
| Campos superiores a 56 bytes | 29 | 28 |
| Familias con campos superiores a 56 bytes | 22 | 21 |
| Campos >=64 bytes | 11 | 10 |
| Campos >=66 bytes | 8 | 7 |
| Familias con campos >=66 bytes | 7 | 6 |
| Campo problemático del zombi | 66 | 56 |

Comparación de las 117 filas de ambas auditorías: la única diferencia es la tercera línea del grupo 2030, registro de ayuda 59, campo 2, token 113. Original japonés: 40 bytes; A09AI: 66; A09AJ: 56. La prueba A/B histórica restauró el sprite. El análisis estático detecta el caso anterior y la prueba negativa sintética de 66 bytes. Las cifras excluyen NUL. El original japonés alcanza como máximo 44 bytes en este catálogo.

### Prioridad alta por semejanza con el caso zombi (>=66 bytes)

Los nombres son orientativos del maestro; los identificadores inequívocos son los de la columna ID. Los tres números son longitudes de los tres campos, no ancho visual.

| ID | Familia | Registro ayuda (base cero) | Bytes |
|---|---|---:|---|
| 1060 | Kunoichi | 46 | 68 / 60 / 35 |
| 1180 | Espadachina mágica | 57 | 61 / 56 / 66 |
| 2010 | Espíritu/Fantasma | 58 | 66 / 54 / 44 |
| 1200 | Soldado angelical | 138 | 29 / 55 / 79 |
| 2230 | Entei/Ifrit | 140 | 51 / 44 / 71 |
| 2240 | Arma de producción en serie/Robot de copia | 141 | 70 / 71 / 50 |

Otros casos de frontera 64–65: 1090 (caballero pesado, máximo 64), 2060 (dragón maligno, máximo 65), 2210 (ave monstruosa/cocatriz, máximo 65). Otros 18 campos tienen entre 57 y 63 bytes. Las 89 líneas restantes cumplen el criterio provisional, incluido el zombi corregido. En total, 21 familias merecen revisión preventiva, no 21 fallos reproducidos.

## Control preventivo acotado

```sh
python3 audit_creation_selector.py JP.iso CANDIDATA.iso --csv selector.csv --json selector_qa.json
```

El umbral conservador de 56 bytes sin NUL procede del caso zombi, no de una demostración de capacidad universal. Una candidata con longitudes mayores devuelve FAIL y exige evaluación de riesgo antes de dar el selector por certificado. El script general audit_charhelp.py se conserva como auxiliar y diagnóstico histórico, no como criterio de bloqueo de descripciones fuera de este selector. No truncar ni modificar sprites ni cambiar traducciones aprobadas para hacer pasar el control. Si el perfil del ejecutable cambia, revalidar la ruta y la capacidad del consumidor antes de adaptar el control.

Pendiente: prueba en PPSSPP con las seis clases prioritarias, las clases limítrofes, navegación repetida entre clases vecinas, cambio de rangos si está disponible y reapertura del selector de creación. Repetir con variantes DLC activas si estas modifican la ruta. Sin entorno gráfico disponible en esta sesión; no se afirma que esas clases sufran la desaparición, ni se certifica ausencia de regresiones. No se genera parche nuevo ni se cambian textos, gráficos o datos de la ISO.

## Estado editorial

Se acepta la evaluación contextual registrada en talk_decisions.csv y se conserva sin cambios: tres correcciones, cuatro mejoras, dos opciones, una referencia cultural pendiente y diecinueve intervenciones que se conservan. El usuario confirmó que las decisiones lingüísticas están bien. Las opciones siguen siendo opciones y la referencia pendiente requiere evidencia; la auditoría no equivale a reinserción.
