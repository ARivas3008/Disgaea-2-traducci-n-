# V92-C11/C12/C13 — parallel04
Base 7ac4314035c96c1acfd915d6cfd7e91e269d1bcd. 113/119 bloques íntegros estáticamente (65 menús, dos listas explicativas reclasificadas, 39 eventos, siete residuales); el mensaje 0B de evento 102 tiene delta separado probado sobre cuerpo original. Cinco menús bloqueados, integración 102 sobre P07-A pendiente. No se certifica PPSSPP, fuente, dimensiones reales ni fusión C03/C04/C05.
1197 registros físicos, 109 deltas únicos. 18 EDAT y cinco variantes. Reversión SCRIPTPACK exacta y START descomprimido exacto; la salida LZS experimental usa literales, puede aumentar tamaño. No se modifica maestro ni EBOOT.
## Archivos
SCOPE.json inventario fijado; QA.json hashes y comprobaciones; CONFLICTS.json bloqueos; EVENT102.json delta separado; ANALYZE_MENU.py analizador de registros.
El ZIP entregado en el chat contiene el aplicador completo, DELTAS.json, informes de elecciones/eventos/residuales, QA de los 18 EDAT, y SHA256SUMS.txt. No se encuentra alojado en esta rama: SHA256 f2557127d929c097f8e31c310530f02e9e7894217a9d0f153f50833bc61db2e7.
## Comandos observados
01 texto CP932 NUL; 02 página; 03 fin de grupo observado; 14 candidato a opción y contador inicial; 0C seguido de tres bytes little-endian candidato a evento; 0B opaco, conservar; FD candidato a retorno. No se certifica semántica de botones o saltos. Para opciones largas no reducir traducción; para ausencia de RARITY, resolver editorialmente sin modificar maestro en esta rama.
## Aplicación
Extraer ZIP. `python APPLY.py pack SCRIPTPACK.DAT SCRIPTPACK_OUT.DAT`; `python APPLY.py base START_JP.LZS START_OUT.LZS`; `python APPLY.py <SHA256 original START DLC> DL_JP_00.EDAT DL_JP_00_OUT.EDAT --edat`. Reversión --reverse, salida nueva. No distribuir recursos completos. Evento 102 separado: aplicar sobre cuerpo 922, con hash original o hash parcial P07-A y ancla única. No reemplazar todo TALK con un cuerpo.
