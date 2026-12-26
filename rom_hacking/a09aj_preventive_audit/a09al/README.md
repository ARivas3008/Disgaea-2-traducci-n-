# A09AL — restauración de texto original del zombi

Candidata experimental acumulativa solicitada por el usuario tras A09AK. Restauración exacta de la tercera descripción de clase 2030, registro de ayuda 59, token 113, del acumulado A09AI (66 bytes de texto antes del NUL). Se conserva íntegro el presupuesto dinámico del selector A09AK. Ningún otro texto, recurso o byte de ISO cambia fuera de la ranura prevista.

- A09AK: «Se recupera por completo al vencer con un ataque normal.» (56 bytes).
- A09AL: «Se recupera por completo al derrotar a un rival con ataque normal.» (66 bytes; exactamente la ranura A09AI).
- Las tres líneas de la clase pasan de 56 / 53 / 56 a 56 / 53 / 66 bytes. Se comprobaron las otras 116 líneas sin diferencias.
- El bloque del selector es idéntico a A09AK. Se ejecutaron siete casos del intérprete de instrucciones del bloque con costes conservadores correspondientes a los 175 bytes de las tres líneas restauradas; todos pasan. Esto no sustituye la ejecución visual del selector en PPSSPP.

## Reconstrucción y uso

```sh
python3 build_a09al.py JP.iso A09AK.xdelta A09AL.xdelta --iso A09AL.iso
python3 verify_a09al.py JP.iso A09AI.iso A09AK.iso A09AL.iso --json profile_qa.json
```

El resultado A09AL.xdelta es acumulativo autónomo para la **ISO JP original ULJS00183**, no un actualizador de A09AK. Tamaño: 89 206 254 bytes. SHA-256: 7320ee0d859652b1699463e1250f7de01445d8956fe6debe729d99e121261d54. El cambio se limita a 33 bytes distintos de la ranura de 112 bytes. Verificación de identidad de ISO y de la ranura original documentada en build_qa.json y profile_qa.json. Pendiente prueba visual de que el sprite se presenta correctamente en el selector con la descripción de 66 bytes; no se afirma certificar esa regresión todavía.
