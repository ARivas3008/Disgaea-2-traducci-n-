# A09H — QA de save state (19/12/2026)

## Insumos verificados
- Juego: ULJS00183, revisión 1.02.
- Emulador realmente ejecutado: PPSSPP SDL v1.20.4 (Linux).
- Save state aportado por el usuario: ULJS00183_1.02_0.ppst (9 430 780 bytes); SHA-256 `f513c76c250bff733dc33ca675c790cc51bfc6ed5ba943ad42bd7b94a6909824`.
- Cabecera de save state: revisión 5, compresión 2, versión creadora v2.0.1; sección SaveStart versión 6, identificador ULJS00183 y revisión 1.02.
- Integridad de compresión: Zstandard descomprimido correctamente, 40 107 099 bytes.
- ISO A09H: SHA-256 `3dce3b5841fdcdd56db9d39ac90378cbb615bbfe232b650e4a28fcb2489bc0c6`.
- Delta acumulativo A09H: SHA-256 `4ab31709a6d106c7e5a1508d11026f1864b6402043959dd6f2639c82b7e9c233`.
- ISO japonesa original: SHA-256 `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`.

## Pruebas
Se ejecutaron ambas ISO de forma independiente, con perfiles limpios y la opción `--state=FILE`, sin modificar el estado aportado.

| ISO | Resultado observado |
|---|---|
| A09H | `Load state failure: Failure at SaveStart`; después arranque normal del juego registrado |
| JP original | `Load state failure: Failure at SaveStart`; después arranque normal del juego registrado |

## Interpretación y siguiente paso
El rechazo idéntico en la ISO original y en A09H, junto con la cabecera v2.0.1 y el payload descomprimido sin error, apunta a incompatibilidad de formato entre PPSSPP v1.20.4 y v2.0.1. No se ha confirmado visualmente el escenario guardado, ni se califica este resultado como regresión de A09H. Se requiere un ejecutable Linux de PPSSPP v2.0.1 o un save state creado en v1.20.4 desde la misma escena. No se ha alterado la ISO, el estado ni los recursos de traducción. El parche permanece experimental; no se adelanta el checkpoint editorial ni se certifica la escena.

No se publica el save state, las ISO ni los recursos originales.
