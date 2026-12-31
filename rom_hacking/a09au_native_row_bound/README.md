# A09AU — reparar terminación física de filas TALK (2026-12-30)

**A09AT queda retirada como candidata para jugar** por la regresión confirmada por el usuario en la escena de Etna. A09AU es acumulativa sobre ULJS00183 japonesa original; no modifica decisiones lingüísticas, vídeos, audio ni gráficos.

## Causa reproducida

La captura del usuario corresponde a talk07_jp.dat, registro físico 922, evento 702, índices de banco A09AT 13862/13863/13864. Los tres registros y etiquetas de identidad son correctos. El fallo no procede de una lectura de vecino ni de una cadena duplicada en el máster. La regla A09AT calculaba 101 bytes sobre los bytes compactos del banco, mientras el parser expande cada glifo a 2 bytes en una fila residente de 112 bytes. Las dos primeras filas reales ocupaban 112 bytes, y su NUL quedaba en el primer byte de la siguiente fila, que se sobrescribía al dibujarla. La tercera fila tenía 32 bytes.

Se ejecutaron las rutinas reales de lectura de banco, parser y escritura nativa en PPSSPP 1.20.4 mediante un arnés diagnóstico que utiliza los tokens exactos del evento, sin simular I/O. En A09AT la lectura de C-string desde los tres inicios dio 256, 144 y 32 bytes excluyendo NUL. En A09AU dio 82, 90 y 84, coincidentes con las tres filas esperadas y sin contaminación. Con el guard de A09AU e inyectando los tokens A09AT antiguos, se obtuvieron 110, 110 y 32: el guard impide invasión, aunque omite glifos excesivos en esa inyección deliberada. Contador de errores de banco cero en los tres casos. El fixture modifica la entrada y dos salidas del parser solo en copias de prueba, no en el parche entregado; no es una reproducción visual completa de la cinemática. Ver A09AU_NATIVE_SCENE_QA.json.

## Corrección con dos barreras

1. Reflow: medir 340 px con la métrica de la ruta original y **101 bytes expandidos incluido NUL** tanto en inline F0 como en banco. 50 glifos como máximo de presupuesto, 55 de límite físico (110 bytes + terminación en stride 112); páginas hasta tres filas, no dividir palabras ni cruzar pausas/controles. Las líneas pueden quedar por debajo de 340 px por el límite físico. No aumentar stride ni cambiar escala/tipografía.
2. Protección MIPS en escritor 0x08891ac8: si el índice de glifo es >=55, consumirlo sin almacenar ni incrementar índice. Mantener el NUL del final de fila, continuar la lógica de presupuesto nativa. Solo se alteran 8 y 16 bytes del escritor y su espacio NOP autenticado, además del contador del banco. El límite de seguridad no sustituye la paginación: ningún diálogo ordinario entregado alcanza el guard.

Las opciones, dinámicos, blancos, grupos opacos y pausas siguen byte-exactos. 66 filas protegidas superan 101 bytes proyectados pero no 111, y se conservan sin modificar las opciones ni la expansión dinámica. 186 filas opacas tienen marcador/payload corto, <=49 bytes; no se certifica su semántica. La auditoría no simula valores dinámicos de juego.

## Auditoría independiente

- 18 tablas del juego base, 16 136 registros físicos, 18 164 bloques elegibles, 9 929 grupos reubicados en 6 379 registros. 52 918 → 57 938 filas, 25 166 → 26 415 páginas. La capacidad real exige 5 020 filas adicionales, sin omitir palabras.
- A09AT: 6 623 filas físicas de prosa base y 466 de dos variantes TALK DLC superaban 111 bytes con NUL. A09AU: 0 de 57 938 y 0 de 8 980 respectivamente; máximo 101 bytes y 340 px. Antes había 24 013 y 1 472 por encima de 101.
- DLC: 18 EDAT, 2 TALK únicos, 3 968 grupos elegibles, 1 056 modificados en 436 registros. 8 608 → 8 980 filas, 4 400 → 4 466 páginas, 5/5 archivos START únicos verificados en descompresor nativo por RAM exacta, no activación de cada DLC.
- Banco 16 733 → 19 800, 3 067 nuevas filas. Todas las anteriores se conservan byte-exactas; nuevos índices validados. No se alteran tablas gráficas, vídeo, audio, nombres ni otras rutas.
- Reconstrucción VCDIFF completa desde JP y comparación byte-exacta con overlays declarados; lectura independiente de registros y preservación de palabras, signos y comandos. ZIP CRC y SHA-256 de 18 miembros. QA de guard nativo recién ejecutada.
- Pendiente: pantalla concreta de Etna en partida normal, Asamblea y prueba Android, activación de DLC. La regresión técnica está reproducida y corregida en el parser real; no se certifica el juego completo ni el fallo de vídeos publicitarios.

## Recuperación y distribución privada

- Original JP SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.
- Parent A09AT ISO 4d74063db416cadc97a331b832759604054f6c322842a861f12cd4488b0c7bb4.
- A09AT xdelta 8328ffc85ba52788fe8d388cf1f2b42f67a6317ccb86549f746b18d2dfc1580c, DLC db5b13c51acfe8366f6b939ff49f8b0e5f15f5edc7d590af1ddf84b1a2400c20.
- [A09AU xdelta privado](https://drive.google.com/file/d/1znUl1xJ04ouQ16Leh5ZCXGoUg6I1UIga/view), 90 381 050 bytes, SHA-256 b5bc038333996c869c7ef456d37366035819e9a1e144272611025a8d42adfac4.
- [A09AU 18 EDAT ZIP privado](https://drive.google.com/file/d/1nR6IW6PN0C3vz-K0IUSibKXUppxwCDbX/view), 68 477 180 bytes, SHA-256 efb9fe90f84cc4d9618375a6f3bbe5bdd10563933004ebba75a1b7175c67038a.
- ISO resultante 865 333 248 bytes, SHA-256 150eb99fc3b8c5769500f385a88023ca2d0ae9ffeacf1812fe52575467baff14.
- Drive verificó hashes y tamaños de ambos artefactos; Library no pudo retenerlos por cuota. Aplicar el xdelta sobre JP original y sustituir a la vez los 18 EDAT, cargar partida normal. No publicar ISO, EDAT de origen, recursos, texto de juego ni estados de usuario.

## Reproducción privada

Copiar fuentes de esta carpeta a un directorio privado y preparar JP.iso, A09AT.xdelta, A09AT_DLC.zip autenticados. Linux, Python 3 y g++.
```
python prepare_a09au.py
python build_a09au.py
python verify_a09au.py
python audit_native_rows_au.py
```
El generador mantiene las fechas ZIP fijadas para una salida reproducible. La preparación documentada no se reejecutó desde la carpeta publicada; el generador y auditores sí se ejecutaron con fuentes autenticadas de trabajo. Para el arnés real, extraer PPSSPP 1.20.4 AppImage en emulator/squashfs-root, compilar gcc -shared -fPIC -O2 a09an_qa_hook.c -ldl -o runtime/qa_hook.so, chmod +x runtime/launch.sh; ejecutar native_scene_au.py y verify_dlc_a09au.py. Los scripts extraen los tokens del usuario de la ISO autenticada, no contienen el diálogo literal.
