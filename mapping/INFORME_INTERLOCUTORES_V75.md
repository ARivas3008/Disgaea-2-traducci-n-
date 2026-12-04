# V75 — Cierre documental de los 1.038 selectores de interlocutor

Se conservaron el universo y los índices V21. Se completó el cruce de las 164 filas residuales de V74: 148 intervenciones con respaldo nominal, contextual o de rol (dos de ellas con respaldo limitado) y 16 registros técnicos de demostración. Resultado: 1.038/1.038 filas clasificadas con evidencia, cero filas sin revisión; no equivale a 1.038 identidades personales ni a certificación dinámica.

## Revalidación binaria
Se reabrió el ZIP japonés recuperable (718767477 bytes de flujo ISO en esta sesión; truncado) y cinco revisiones únicas de DLC. char.dat SHA-256 ddaac2d49c254c26d699ebcacdd7f2305884bb63a38de7b55918e125f5066bf9. Los 73 registros distintos que respaldan las 363 filas V74 coinciden con los valores originales (huella FNV-1a32 sobre puntos Unicode b6c187f4). Las 164 filas residuales corresponden a 104 bloques y 107 combinaciones bloque-selector; todas tienen al menos un patrón 05+LE16 (rostro) o 08+LE16 (nombre) en los bytes. 172 apariciones candidatas en total, no 172 interlocuciones. La huella de las 107 claves archivo/registro/evento/offset/selector, FNV-1a32 eae311b6, coincide entre la lectura binaria y GitHub. FNV no es criptográfico. Para el nombre 22 del evento 1701, las dos primeras líneas CP932 se cotejaron individualmente con anclas 0x1A627 y 0x1A8D3; el rol es reportero, no se inventa nombre propio.

face.dat: 101 entradas en cada una de las seis tablas (base y cinco DLC), 606 entradas delimitadas, sin sobrante. Los seis catálogos tienen los mismos IDs; los retratos 6330,6300,6540,300,1110 son idénticos por hash de registro. 420 y 430 existen, 440–490 no aparecen literalmente. No se deduce de ello que una rutina de respaldo no exista. Los 16 demos se clasifican por su texto デモ y selector, no por identidad nominal. El selector 3703 de 2002416 (dos variantes) existe en los bytes, sin retrato ni alias demostrado; su rol de participante de torneo es candidato según V14 y el texto de inicio/derrota. No se afirma identidad personal.

## Distribución
| Estado | Filas |
|---|---:|
| Corroboración heredada V21 | 511 |
| Respaldo nativo V74 | 363 |
| Nombre/rol contextual V75 | 120 |
| Rol corregido Anciano Geo | 7 |
| Distinción Papá/protuberancia | 17 |
| Reportero sin nombre | 2 |
| Rol candidato limitado 3703 | 2 |
| Registro técnico demo | 16 |
| Total | 1038 |

Las siete filas 1110 de eventos 607 y 1104 se proponen como Anciano Geo, no Adivino de objetos; la referencia inglesa aportada (líneas 4962–4991 y 8005–8021) lo distingue de la familia 3006–3009. El selector 6300 se comparte entre la protuberancia y Papá tras el intercambio de cuerpos (JP 10848–10857). 500 remite a la unidad ロザリー？ y gráfico 300, con identidad narrativa Zenon verdadero según escena; no implica retrato exclusivo. Pleinair 6330 y Fubuki transformado 6540 se contrastaron con retratos y diálogos. Las autodenominaciones Drago/Hilda/Jeda (evento 1211) respaldan nombres de personajes aunque usen gráficos de clase. Se conservan roles para los NPC genéricos, sin fabricar nombres.

## Entregables
- V75_INTERLOCUTORES_164.tsv: evidencia, etiqueta propuesta, estado y límites de cada fila residual.
- V75_INTERLOCUTORES_CONSOLIDADO_1038.tsv: unión sin solapamientos de 511+363+164 filas únicas.
- Paquete local Disgaea2_V75_interlocutores.zip: 107 claves nativas con hashes y ventanas hex, 606 registros de retrato, 73 registros char revalidados, tabla de selectores, QA y código reproducible. Las comprobaciones se ejecutaron en Python; el script independiente empaquetado reproduce el subconjunto de claves y retratos.

100 % de cobertura documental del catálogo, incluyendo los demos. 1022/1038 filas son atribuciones narrativas con corroboración o respaldo de distinta fuerza, 16 son técnicas. 1020/1038 si se separan además los dos roles de evidencia limitada. Se conserva el indicador estricto V21 (511/1038); no se eleva por el mero hecho de localizar un patrón binario o un candidato gráfico. No se modificó el guion, ISO o DLC, ni se ejecutó PPSSPP. Sigue pendiente la certificación funcional y de selección en ejecución.
