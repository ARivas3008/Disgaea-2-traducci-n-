# RC13D-P20 FULL — GAME OVER / STAGE CLEAR
Base exacta P19 ISO SHA-256 1b4082883438c53c23304bc3a4873eb3827783ee413cccfedca4d1f06a808d43.
Salida P20 ISO SHA-256 fc7d6eca345e6932ad6ff3f3172977c04994186cf67f476908156849a486a824, 862769152 B.
START SHA-256 2e4a8ba4f50a606e3c1d17c5951a56f115c9c28c0696791fda31a27ce50f653d, 4963019 B; cabe en el espacio asignado. Solo START y longitud ISO9660 modificados. El código de reinserción verifica todos los otros miembros START y bloques ANM.
## Cambios
ANM ID9001: grupo 2 GAME OVER -> FIN DE LA PARTIDA (14 letras), grupos 4,5,6 STAGE CLEAR -> FASE SUPERADA (12 letras). Grupos 0,1,3 de P19 conservan composiciones y transformaciones referenciadas, con enlaces remapeados. Atlas, CLUT y 21 rectángulos conservados. Bloque 45900 ->61708 B, 111->123 pistas, 1411->1627 composiciones, 924->1741 transformaciones. SHA bloque de3755ddfcd43705af8252f681def2f4b126720ec47fdf1657a5db47e25b20c3. Límites de referencias y alineación comprobados. Se distribuyen las letras adicionales entre los tiempos de pistas originales; en grupos 2,4,5 se sigue política experimental de P19. Para grupo 6 se mantienen tiempos, escala y valores verticales originales, se traslada la componente horizontal respecto del primer keyframe y se conservan valores atípicos de posición (p.ej. -32640) sin interpretar. Este tratamiento no demuestra que el motor interprete todos los keyframes como se supone; requiere prueba visual, especialmente la transición de grupo 5 a 6. No se afirma movimiento idéntico.
## Instalador
25 capas verificadas mediante ejecución Linux desde ISO JP original. 103 recursos, 95/96 anteriores idénticos (manifest.json ampliado), 6 deltas nuevos + manifiesto DLC. Instalación desde originales de los 18 EDAT: PASS; todos los hashes coinciden con candidatos P20; PARAM.PBP intacto. Cross-build Windows x64 PASS; no ejecución Windows. ZIP CRC PASS.
Hashes DLC por variante:
00–04 358765b1c26b900d6a72db7e4f23a8dced000d4b542235e9c8c32dfd8094f91e
05–08 980936e321a3c1c333a39c0f75c2fb5d83b4ad9dea02b674c3712e215a24cebb
09–12 0422ffed0d212463aeed8ca4b6ba5fc12495803db8760bad5d7f3eb06b9c77cd
13–16 f17bfeb958a1c52b782731273b30866015e15f2109127e5fb4a64d0da50a2b36
17 411e4ea3c4bab6006205c488d3f74ca93a10546f780eea508a8d6b73c12c6f8b
EXE 31440896 B SHA-256 0ecd4ccfa2e49a511b6be610096e23772e6104189520100e28485f1687fa7c74.
ZIP 29121716 B SHA-256 f2675756b36ef4fa57736ff4c5d6fb83ce89b4bbb73e0822f00dc97bf055d197.
Manifiesto ISO SHA-256 e6ca8dbfc0b6f20dfa27ccdc2cd4389363a2eca00c4713d0f4db0f9eb04108df.
## Límites
P20_carteles_preview.png es composición estática nativa, no captura de PPSSPP. No se ejecutó P20 en combate ni se certifican las animaciones de P19/P20. Candidata experimental. Rebuild.py y extend_full.py publicados para reproducción a partir de P19 y compresor V93-S02; la lógica local se ejecutó, no se volvió a ejecutar el código descargado de GitHub. EXE y ZIP entregados en conversación, no se han transferido binarios grandes al repositorio. No se publican ISO ni EDAT completos.
