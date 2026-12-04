# V92-P06-B — Cierre del subconjunto de conversaciones simples sin controles

De los 42 casos excluidos en P06, se reinsertaron 38 mensajes ambientales sin etiqueta de hablante española (lápidas, portal, navío). Los cuatro restantes (talk01 registros 530, 349, 560 y 596) se transfieren a P08 por el marcador ￥. No se eliminan ni se reinterpretan los marcadores.

Prueba local real: 38 textos únicos, 425 registros nativos, 17 TALK; 13.723 otros registros de esos TALK y 17 recursos hermanos intactos. Los 38 caben en una sola página con el modelo provisional 272 px / tres filas. La nota editorial explícita del registro 277 sobre una comilla ausente se excluye únicamente de la presentación; permanece en el maestro. La reinserción se verifica contra las huellas de JP nativo y la secuencia del maestro, por reversión de cada delta y por relectura del contenedor. El CLI publicado aún no se ejecutó de extremo a extremo.

```sh
python rom_hacking/v92_p06_b/reinsert_environment.py SCRIPTPACK.DAT START_JP.LZS informe.json --allow-experimental --output SCRIPTPACK_P06B.DAT
```

P06 y P06-B son ensayos independientes sobre el original; no concatenar sus binarios. Cobertura: 155 textos simples estáticamente reinsertados, 4 controles trasladados a P08, 1 evento completo independiente; 156/1704 textos con pruebas de reinserción completa. No hay certificación en PPSSPP ni un parche acumulado. El cierre se limita al subconjunto simple detectado en P06; P07 debe analizar los 782 bloques sin alineación nativa y P09 los recursos START/DLC. Ver COVERAGE.json para las claves exactas. No se distribuye contenido binario del juego.
