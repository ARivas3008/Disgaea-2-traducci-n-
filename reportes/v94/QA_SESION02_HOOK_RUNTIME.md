# Sesión 02 — Hook RC03 ejecutado en PPSSPP 1.20.4
Fecha Lima: 2026-12-05. Base original ULJS00183 1.02, SHA256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55 (reverificado al final). No es ISO española acumulativa. RC02 sigue sin bytes locales.
## Resultados nuevos
- Save state slot 0 creado y restaurado tras reiniciar PPSSPP; slot 1 creado en primera línea del ritual tras retirar hook (restauración slot 1 no probada).
- Config persistida: IgnoreBadMemAccess=False, EnableCheats=False, EnablePlugins=False.
- Depurador conectado; site 088A9D1C original c801a38f21a8a302, cave 08801000 72 bytes cero. Instalado hook histórico SHA256 1a4329aef856794757e78e0aeb58e734909da824a3d7e99869dc6fa18bf38a02, site 0004200a00000000, comprobación por desensamblado.
- Invocación natural: breakpoint PC 08801000, retorno 088A9D24, avance original 14, cursor 44→58. Segunda entrada natural: s2=0x84 y s1=0x9F.
- Ensayo controlado en esa entrada natural: s2=F0, s1=40, puntero FTD 09640D00, dirección métrica 09645440. 7/7 correctos en ejecución MIPS del emulador:
| FTD high | Puntero | Esperado | Observado |
|---:|---|---:|---:|
|0|válido|15|15|
|7|válido|8|8|
|10|válido|5|5|
|14|válido|1|1|
|15|válido|14|14|
|255|válido|14|14|
|10|nulo|14|14|
- Primer intento descartado: el arnés escribió a2/t1 en vez de s2/s1. No fue una regresión del hook. Se restauraron registros y memoria, se desensambló la rutina y se repitió con operandos correctos. En ensayo correcto se restauró FTD original, puntero y registros; se ejecutó la ruta natural antes de reanudar.
- Hook retirado: site original exacto y 72 bytes de cave nuevamente cero. Capturas de la misma línea japonesa con y sin hook: recorte (80,408)-(560,449), 19680 píxeles RGB comparados, cero diferentes; cuadro completo 1851 píxeles diferentes. No extrapolar a otros diálogos. 
- Log no contiene coincidencias Bad memory access / Bad Execution Address; cobertura de logging limitada. Contiene errores de desconexión de socket 104 del depurador. Audio dummy.
## Evidencia
Paquete local entregado por chat: Disgaea2_QA_V94_sesion02.zip SHA256 23676df1f443a7bafa7f4c1244f6c4626ced219dcaf196cd870f1dcb1c4041c7, 4.442.444 bytes, CRC ZIP comprobado. Incluye 8 capturas reales, arneses, logs, configuración y QA JSON. No se publicaron las imágenes binarias en GitHub; hashes de evidencias principales:
- 17_hook_retorno.png: 5b3964094c65c5d405ba6e6da29dd76012c82ba48e9ac53fb4d016eb1c672e47
- 18_dialogo_hook.png: a9c73e9f0bfaf1168c56a5b3dcfdea6992dffe5f682c482cae62eca9b3d10768
- 19_dialogo_restaurado.png: 65fc0f016c21a40809ff567b8fe34c03bfc8a30716c58eb300e7bc8a8b9b3f98
- hook_f0_controlado.json: aa5258653f0c2ed86f1709a363166e836c75b5cec3dd5ef1d63ce78273023e9f
- Slot 1 local ULJS00183_1.02_1.ppst SHA256 351fffeaa06c0029c5be1e5e59a06e5a59d28c97ba292bb66ee942ec9642ead1 (no distribuido).
## Pendiente / criterio de cierre
Estos siete casos son inyecciones controladas de registros/métrica, no siete glifos españoles renderizados. El hook altera t0 y puede alterar t1; todavía falta auditoría de registros vivos y todos los escenarios. No se certifica hook persistente, F0 con fuente española, paginación proporcional, ritual completo, primera batalla, 426 registros, Axel, DLC, audio ni instalador. No se modifica main, ni se publica EXE. Próximo punto: restaurar slot 1 y ensayar alias F0 reales en fuente española y reinserción.
