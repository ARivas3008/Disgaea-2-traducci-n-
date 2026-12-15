# P17B FULL — QA real con los tres guardados JP

ISO probada: SHA-256 5f9f9907ceca671ee4d06b6a6cff3911e06b0a85d007750faef04c97276c421c (862769152 B). PPSSPP 1.20.4, Linux, OpenGL software, resolución interna 1x, frame skip 2/automático, sin sustituciones de texturas ni plugins. Perfiles independientes; los tres ZIP etiquetados Europe contienen ULJS00183DISGAEA000 y PARAM.SFO japonés. Se utilizó Continuar y la utilidad nativa de carga. No se modificaron originales ni se guardó dentro del juego.

| ZIP | Capítulo | Nivel | Ciclos | Tiempo | Resultado |
|---|---|---:|---:|---|---|
| Disgaea 2 - Dark Hero Days (Europe).zip | 2 | 385 | 2 | 96:38:04 | Load completed; pueblo |
| Disgaea 2 - Dark Hero Days (Europe) (1).zip | Final | 9999 | 8 | 85:36:42 | Load completed; campamento |
| Disgaea 2 - Dark Hero Days (Europe) (2).zip | Final | 3162 | 11 | 210:47:39 | Load completed; aviso DLC sin instalar; repetición con DLC P14 traducido: campamento y menú |

SHA-256 DATA.BIN (orden tabla):
- dee1906ddc1e88645fb0696aafa6cd073a28b67175c2eab1fa04a000076282d6
- eff5547286f919915db784c48676a7b7df9aa491cdb26db8aee3d603bc0cfb15
- 6a4ea5868202cdce9bbb118ad36de04922340d4f2d78881c979af3cfe1593c50

Después de cargar se cotejaron los 9 archivos DATA.BIN, PARAM.SFO, ICON0.PNG de los perfiles contra sus ZIP: 9/9 idénticos. Se observó aviso de guardado de firmware antiguo de PPSSPP; no se reescribieron las partidas. DLC instalado en el tercer perfil en PSP/GAME/ULJS00183: los 18 EDAT P14 y PARAM.PBP son idénticos por SHA-256 a la salida verificada del instalador FULL. La carga posterior llega a campamento y menú; aún no se certifica todo el contenido DLC.

## Incidencias visuales reproducidas
- QA-SAVE-01: aviso por DLC ausente se extiende fuera de pantalla, texto cortado por la izquierda. Ocurre al continuar el guardado 3 sin DLC. Instalar DLC elimina este bloqueo en la repetición, pero no corrige la geometría del aviso.
- QA-SAVE-02: menú del campamento, opción «Conocimientos de combate» desborda el marco derecho y queda cortada por el borde de pantalla. Las demás opciones visibles (Objetos, Equipo, Estado, Ordenar, Opciones, Rendirse, Guardar) se dibujan dentro del menú.
- Presentación/logotipo originales aún visibles en arranque; no se afirma integración de trabajos gráficos paralelos.
- Las escenas específicas de títulos NPC (rutas A/B P17) y propuestas Asamblea P16A aún no se certifican. Se observó menú de campamento y navegación parcial, no se llegó al panel de Estado.

## Evidencias (capturas reales de la sesión, entregadas en conversación)
P17B_guardado1_pueblo.png 2c6fbacf66437448a18b558e510d0f0c92053bafbdd62d0548e2644d3e29da32
P17B_guardado2_campamento.png ecd789b30b8f05851b5caf9a747dd62cd089c40db7e90605b98dd5bfa042297c
P17B_guardado3_con_DLC.png b6936dfbba522d3d016a69827effbcdebda172e329d6b4c8c8273f93419f79be
P17B_guardado3_menu.png 2292917d5b364d69b34f5da8a74bdd0ea10af9a550a4f0116bc86f068fb01b1b
P17B_guardado3_aviso_DLC.png 88db0b3f296f928d28a7ba1ce6231701ffc3f5001e0c576b2c6b850e094deef7

## Política acumulativa
P17B FULL pasa a ser el mínimo funcional de cualquier futuro parcheador: conservar ISO completa desde original, DLC JP (18 EDAT), fuentes, planes históricos, opciones ISO/ISO+DLC/DLC y seguridad de instalación. Verificar hashes y regresiones; no volver al instalador de solo ISO. No publicar partidas, ISO ni EDAT completos. Esta tanda es QA sin modificación binaria ni nuevo parcheador; no supone aprobación definitiva.
