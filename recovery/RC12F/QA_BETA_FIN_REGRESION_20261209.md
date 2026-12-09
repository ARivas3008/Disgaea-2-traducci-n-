# RC12F — betatesting de regresión FIN, 2026-12-09

## Alcance

Prueba real interactiva en PPSSPP 1.20.4 Linux, OpenGL software, Xvfb 960×544, controlador SDL de audio dummy. Se reutilizó la copia diagnóstica FIN-only de la prueba previa y se arrancó en una segunda instancia la ISO original íntegra como control. No se modificó el ELF, no se omitió la inicialización de sonido del juego. No se probó audio audible ni velocidad a tiempo real. La segunda instancia informó audio silenciado. Se cerraron los procesos de juego al finalizar. No se distribuyen ISOs.

## Integridad binaria medida en esta sesión

| Entrada | SHA-256 |
|---|---|
| Original JP, 854360064 bytes | afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55 |
| Copia FIN-only, 854360064 bytes | 50942f70c344a9e73f4c25b54298c4777bb42344aaccda4007e8605fab56d090 |
| FIN original (8192 bytes a partir de 591402480) | 2f9298e048eaaa77930ef2c3ec7cc032bb6ebbfb2abe6b760ece7ff1f2b2b7d6 |
| FIN modificado | 7c5d02fd645fc5e3305ce7e37be24bae0f0b8c2b2bbfda2b31b7aa96bc91d6d0 |

2178 diferencias de bytes dentro del rango FIN. SHA-256 del prefijo y del sufijo externo coinciden por separado entre ambas ISOs. No hay modificaciones externas detectadas.

## Pruebas interactivas

| Prueba | Original | FIN-only |
|---|---|---|
| Arranque hasta presentación | PASS | PASS |
| Menú principal | PASS | PASS |
| Abrir pantalla de carga de partida | PASS | PASS |
| Salir de pantalla sin partidas guardadas | PASS | PASS |
| Seleccionar partida nueva | PASS | PASS |
| Superar Now Loading | PASS | PASS |
| Escenario inicial y primera frase japonesa | PASS | PASS |
| Visualización de FIN al completar historia | NO EJECUTADA | NO EJECUTADA |
| Audio audible y rendimiento en hardware real | NO EJECUTADA | NO EJECUTADA |

La pantalla Now Loading no quedó bloqueada en ninguna de las dos copias completas durante esta prueba. No se diagnostica la causa definitiva de bloqueos anteriores. La captura del menú y la de Now Loading son idénticas byte a byte entre el control y FIN-only. Comparación de capturas de la primera frase japonesa: 515908/522240 píxeles RGB idénticos (98.79%); error absoluto medio 0.075595/255. Las capturas no están sincronizadas por fotograma; no se exige igualdad de todos los píxeles de una escena animada.

## Evidencias

Capturas reales a 960×544 en la conversación; se registran aquí sus huellas, no se incluyen los PNG en este commit.

- qa_rc12f_fin_newgame.png y qa_rc12f_control_menu.png: ffccef6401e0faf07e457782f9fe3dbae37704c2569dafea0db12f6a26a0ec35
- qa_rc12f_fin_next.png: c7eb81bfd1363dfe0f4700e71e2c88296a17e278ff621de6c1d11a2a7a04dca6
- qa_rc12f_fin_newgame_selection.png y qa_rc12f_control_newgame.png: 1f49f571a23679ed7d3025f6a49088e8ad7bee9c93a483b1b59ce0b1bf5f7036
- qa_rc12f_fin_dialogue.png: 1ef6d29fa5a9478dde7263ce317b07f76c7f3a1a47a18f42fe9eafe01c6aed55
- qa_rc12f_control_dialogue.png: c3b9dec67d138b9f781fd3674635057d15a6baeae02140beab1032a67b3d4545

## Estado del acumulativo

Se volvió a consultar GitHub: patcher/windows/assets/manifest.json y base.d2p.gz siguen devolviendo 404. FIN-only no contiene los 17 capítulos en español, prólogo gráfico RC12F, narrativa, tipografía RC11T o DLC. No se certifican esos recursos en PPSSPP, ni se confunde el texto japonés de la escena inicial con el prólogo traducido. Prioridad: reconstruir assets acumulativos, integrar todas las capas y repetir el protocolo hasta verificar cada recurso en su contexto nativo. No se modifica el código de juego ni se crea release. release_allowed=false.
