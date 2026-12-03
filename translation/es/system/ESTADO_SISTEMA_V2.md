# Traducción preliminar de sistema — V2

Fecha: 2026-12-03. Fuente: `script/DISGAEA2_System_JP_V3.txt`.

## Cobertura editorial

6.108/6.108 campos no vacíos catalogados (100 %). Se conserva HABIT_ES_V1 (125) y se agregan 5.983 campos en 19 lotes nuevos. No se cuentan los campos vacíos ni se afirma que el catálogo incluya todos los recursos textuales o gráficos de la ROM.

| Recurso | Campos |
|---|---:|
| HABIT.dat | 125 |
| InProgramTxtDB.dat | 1105 |
| char.dat | 1000 |
| charhelp.dat | 431 |
| dungeon.dat | 218 |
| magic.dat | 744 |
| mitem.dat | 1216 |
| music.dat | 172 |
| THIEF.dat | 78 |
| WISH.dat | 162 |
| darksun1.dat | 122 |
| darksun2.dat | 59 |
| judgment.dat | 67 |
| pirate.dat | 18 |
| room.dat | 41 |
| senator.dat | 64 |
| zukan.dat | 351 |
| Variantes DLC (11 recursos) | 135 |
| Total | 6108 |

## Auditoría

Relectura de los lotes guardados: 3553 + 1450 + 1105 filas, claves únicas en cada conjunto, texto japonés y coordenadas coincidentes con el catálogo, sin campos españoles vacíos. Se verificó adicionalmente que las tres partes de magic.dat contienen sus 744 claves distintas. Los conjuntos restantes están separados por recurso o por tramo de registros. Sin diferencias de multiconjunto en variables printf inspeccionadas. Se corrigieron dos desplazamientos del marcador ⑪ entre las líneas 1083 y 1085 de InProgramTxtDB.dat; la relectura de ese lote no presenta diferencias de los marcadores inspeccionados.

Se preservan marcadores de contenido oculto, símbolos especiales y una secuencia de prueba de kana. Los nombres propios, títulos, abreviaturas y voces de interfaz siguen siendo decisiones editoriales provisionales. Los fragmentos concatenados por el motor necesitan comprobación contextual.

## Reproducción y exportación

Desde la raíz del repositorio:

```sh
python translation/es/system/VALIDAR_SISTEMA_V2.py --output SISTEMA_ES_V2.tsv
```

El validador se agregó al repositorio; la auditoría de esta sesión se efectuó mediante lecturas de GitHub y comprobaciones equivalentes por lotes, no mediante ejecución del archivo Python en el entorno local.

## Pendiente antes de reinserción

Revisión filológica y terminológica, comparación con el parche español existente, interpretación definitiva de códigos de control, verificación de orden de argumentos y fragmentos, capacidad de los campos en bytes, codificación y fuente española, punteros, reinserción y prueba en PPSSPP. No se modificaron binarios, ISO ni los guiones narrativos. No se certifica un parche funcional.
