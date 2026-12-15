# RC13D-P19 FULL — carteles de combate ANM 9001

Base P18A FULL: a6005ff1f441455400d2fbd3ed0b277f0323ebc6851d16d070b9e7aca2a6295a.
ISO candidata P19: 1b4082883438c53c23304bc3a4873eb3827783ee413cccfedca4d1f06a808d43, 862769152 bytes.

## Composición nativa
START_JP.LZS/anm0000.dat bloque 68, ID 9001, offset de bloque 2455412. El bloque anterior coincide con JP original: SHA 9e15e7d942d64e4a0df066d07ab33a78050c98c8aaa23098313fb0015414175f. Se editan tres grupos: PLAYER TURN -> TU TURNO; ENEMY TURN -> TURNO ENEMIGO; STAGE START -> INICIO DE FASE. Se reutilizan píxeles del atlas original 256x96, sin IA, nuevas referencias D/F/I y pistas nativas (7/12/12 letras). Se recalculan posiciones mediante caja alfa de cada glifo, separaciones y centro. Se conservan escalas, tiempos de pistas clonadas, franja y cuatro grupos restantes (incluidos GAME OVER/STAGE CLEAR). Los grupos conservados tienen composiciones y transformaciones originales, con enlaces remapeados. En grupos modificados se ajustan desplazamientos de entrada; para letras adicionales se clona la última pista original. No se certifica todavía la interpolación real. Anchos de composición estática 186/298/266 unidades de atlas.
Bloque: 35324 -> 45900 B; alineación 16 B incluyendo cabecera de longitud. Frames/pistas 109 ->111, composiciones 1377 ->1411, rectángulos 18 ->21, transformaciones 293 ->924. SHA del bloque nuevo 44b7aadc49050eeb420c0345530a92be25955831285408a14dc85de9c65377fc. Atlas y CLUT idénticos; 72 otros bloques ANM y 20 otros miembros START idénticos. START comprimido 4954563 ->4957703 B dentro de 5013504 B asignados; se modifica solo START y longitud ISO9660, sin mover archivos. Otros 46 archivos idénticos. SHA START 917fcd96a667c88aab1e3f4227ac85c78ed5a568547ae059f5c1e2fe94d6399e.
Rebuild.py coincide con blob Git 116779d78e392a7020222ff907c136d85917a556 y reprodujo exactamente bloque y START local. Compresor V93-S02 histórico.

## DLC
Las cinco variantes P14 contienen bloque 70/ID9001 con el mismo SHA original. Se aplica la misma recomposición después de verificar las capas históricas; otros miembros intactos. 18/18 EDAT reconstruidos y comprobados con motor Go desde originales, PARAM.PBP intacto.
Finales por variante:
00–04: 4e0abf779fd7bb94b39c85810594ef83dd565635e3093f47c88264d8ad24c52f
05–08: ca9f592bd642c3e34964006b41fbb9bce99f28618f335236ef7f109d7909e323
09–12: c1ccbfd29e2925efc7d6c8ca92363700a444b2c653849021ef079115a6772b6c
13–16: bec50b2b55724ac18448279050a964430ee40e90fe366d2a49c6395f8ca36979
17: ee050600c3139841f5e415e0ef7931e1c0aa5cccabb5b9df40aba6d3a86f7cdc

## Instalador y QA
96 recursos (88 de 89 anteriores idénticos, manifest.json extendido; 73 históricos exactos), 24 capas ISO, 6 deltas adicionales total 22296 B. Instalación Linux completa desde ISO JP original PASS y SHA final exacto; DLC desde originales PASS; cross-build Windows amd64 PASS. EXE 31410176 B SHA ac31d8198559148ed496eb3b7a232acab424281b98bdd3cce2d389f5d0d98b75. ZIP fuentes/deltas 29089095 B SHA ce8bf1082d5286e2114392358ca0fbbc74660b94fc7313928cfdede07ddc9407, CRC PASS. Manifiesto SHA d3401694f5068d740e402cbcf29f4ec29ec8081a0fd39958f573e497951661b9.
PPSSPP 1.20.4: arranque, menú, carga guardado 1 y pueblo alcanzados con ISO P19, sin reescribir partida. No se llegó a batalla. Previsualización P19_carteles_glifos_preview.png es composición estática de recortes nativos y transformaciones finales, no captura del emulador. No se afirma aprobación visual de los carteles, de las otras animaciones, DLC en combate ni Windows real.
Decisiones editoriales: TU TURNO / INICIO DE FASE / TURNO ENEMIGO; GAME OVER y STAGE CLEAR no modificados. Mantener como candidata experimental. Distribución EXE y ZIP por conversación, no transferencia binaria a GitHub. extend_full.py permite reconstruir los recursos y cambios Go a partir de una copia del árbol P18A FULL y DLC P14 verificados, se publica como script de reproducción; no se reejecutó la copia remota completa. Los binarios comerciales no se publican.
