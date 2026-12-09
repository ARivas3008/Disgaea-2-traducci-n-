# RC11X — prólogo gráfico nativo
Solo se modifica anm7101.dat/block1/plane0. Se conservan los once textos de ANM03 JP→ES; EN es exclusivamente donante de píxeles. Sin fuente externa. Se recortan 28 caracteres directos; se componen E U Y q z y áéíóú desde trazos donantes. Se vuelve a cuantizar la intensidad y se reconstruye la sombra con índices de la CLUT JP. Escala uniforme 0.7823240589198036; se mantienen los 11 rectángulos japoneses. El fondo y las cabeceras no se modifican. No es una copia idéntica de la tipografía inglesa a tamaño original: la escala y los caracteres compuestos son decisiones para encajar la traducción.
- 512×512, 4bpp, 131072 bytes, offset ISO 610682240.
- Plano original SHA256 4d5f2a5d10fd12b0421be45dafd790498882f602e008f06df3eb00d016c26dad.
- Plano ES SHA256 98d71cbcbc7eb4b5e72f3992b41b63d34288020afa734d2734677989bc572770.
- 44581 bytes y 84680 índices cambiados; píxeles externos a los rectángulos idénticos. Reempaquetado y XOR reversible comprobados.
- Miembro ES SHA256 de8419fccbd4e5fc020060b7c2afe3c2d2e79caf646aaf1d1927669093d142ba.
- ISO diagnóstica con solo este cambio, escrita y releída: SHA256 0be1de5534c325ddb3f117c0f0ab3c7de6bd5056aa0bdc139ae67cd38e8d246c. Se eliminó la copia temporal.
- Manifiesto aislado SHA256 c6a20e65d03f12445ac14ab477e671a94dd7b2c568e9ec9941c2c28b17d71442.
- Generación y prueba ejecutadas en Python local por celdas equivalentes; CLI publicado no ejecutado desde clon. No se publica arte original ni ISO. El manifiesto aislado aún no sustituye el provisional dentro del motor acumulativo: hay que regenerar el manifiesto de 20 rangos sustituyendo, no duplicando, el rango del prólogo y fijar su nuevo hash. Sin compilación EXE ni prueba visual PPSSPP.
