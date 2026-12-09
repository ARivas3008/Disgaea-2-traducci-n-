# RC11W — Extracción comparativa del prólogo
Solo lectura. No se han alterado las ISO, el maestro JP→ES ni la reinserción de texto.

| Campo | JP | EN |
|---|---|---|
| ISO SHA256 | afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55 | f1ca5053689ac2b3a9c9cd44812161123cf0e42e4217a03fcb6439c1c0695028 |
| ISO bytes | 854360064 | 793870336 |
| Contenedor | ANMPACK.DAT | ANMPACK.DAT |
| Miembro | anm7101.dat (153) | anm7101.dat (153) |
| Offset ISO | 610416640 | 442411008 |
| Bytes miembro | 396672 | 331152 |
| SHA256 miembro | dbb667917ce652a043b2e36035014400cd9037b8ad40abbbd6e88b5183614bc2 | 7210c9a81a6e5c2a142f30229b3b02bc62ee14abf5eb71c6c1cf2c2bcf1aa8eb |
| Texto: bloque 1 plano 0 | 512x512, 4bpp | 512x256, 4bpp |
| Offset del plano en miembro | 265600 | 265616 |
| SHA256 plano texto | 4d5f2a5d10fd12b0421be45dafd790498882f602e008f06df3eb00d016c26dad | 79e7880a640ef346550e034be39735d346cb39ae0ba775714eaa0eae4a0fa8fb |
| SHA256 CLUT texto | 0e8a0e28e0a31b99af7124defa2ffa282c920b07a05b4296ea6bd5af43ae2db0 | 2bc3a366edd3d889f28f9a7d0657afd98e380507424e109a5db381a2aaab0435 |
| SHA256 PNG texto | a02d67acc777c60e006a094ef8754e8292c2d59df855b268029649bf0f71439b | 910802df6365159e2139d9774c67d9016e649b80dad5b74315c97ca433388fcc |

Bloque 0: atlas decorativo idéntico en ambas ediciones, 512x512, 8bpp, SHA256 plano 8aad1eaf9e8d80c81363bbf327d67276b1c99c9c09ff8328f0693643442fa01e; CLUT 4d8a70231eb1843b7b515a37dfe6c3b973bf608d3507589783e9f6490f7e4390; PNG 67860c9eef27841a28b5e3e4462c3cc5b883dd4d7096ec9c9617dd9e477b886a. Los 4 planos superaron desentrelazado/reempaquetado exacto. PNG RGBA extraídos con primer banco CLUT a dimensiones nativas. Texto JP 11 líneas, EN 7; comprobados visualmente. No se trasplanta la textura EN completa ni se traduce desde inglés. Futuro trabajo: segmentar glifos ingleses, construir caracteres ausentes y componer las 11 líneas españolas en el atlas JP.

Extracción ejecutada localmente con las mismas funciones de lectura y desentrelazado; el nuevo CLI publicado no se ejecutó desde un clon. Los PNG originales se entregan localmente, no se publican recursos comerciales en GitHub. No se ha compilado una nueva ISO ni un EXE en esta fase.

Estado heredado: RC11V integra 17 carátulas y un plano de cierre FIN en el código del parcheador; no hay certificación de todos los cierres por capítulo ni EXE acumulativo validado. Véase rom_hacking/v94_rc11u_chapters/README.md.
