# A09AQ — Inserción dinámica TALK sin pérdida de caracteres
Base acumulativa A09AP. La versión japonesa original de ULJS00183 es la única fuente para aplicar el xdelta. No sustituir los DLC A09AN.

## Causa comprobada
Las cuatro ramas del intérprete TALK (8194, 8190, 8197, 8198) usaban strlen/2 y strcat: interpretaban el texto dinámico como pares de bytes aunque la base española mezcla ASCII de un byte y glifos F0 de dos bytes. Al llegar un texto impar, el siguiente glifo sobreescribía el último byte. El registro DB 725 contiene correctamente Lanza; no es una decisión lingüística.

## Corrección
La rutina compartida convierte ASCII imprimible a los glifos F0 ya existentes, conserva pares F0/SJIS, mantiene el cursor por glifo, limita lecturas por campo, reserva espacio para los caracteres restantes de la línea y limita la escritura a 55 glifos/110 bytes más terminador dentro del stride de 112 bytes. La tabla se aloja dentro de instrucciones redundantes de las cuatro ramas. No cambia el tamaño del ELF, los textos, el banco, las imágenes, los vídeos ni otros archivos. A09AQ modifica exclusivamente cuatro intervalos de 124 bytes del ejecutable de A09AP.

## Pruebas
- PPSSPP 1.20.4 ejecutó el código MIPS real en una copia QA con 32 casos: las 21 categorías DB, los cuatro campos, combinaciones ASCII/F0/SJIS, números, límites y pares incompletos. Se comprobó contenido, cursor y sentinel de la siguiente fila. La copia QA no se distribuye.
- Evento 2690001: las 21 categorías caben sin abreviar; máximo 224/320 px y 34/55 glifos.
- Se revisaron los 241 tokens en TALK base y los 18 DLC (dos contenidos TALK distintos con igual inventario de tokens); la corrección es en el ejecutable compartido, no en los EDAT.
- Se reconstruyó el xdelta completo desde la ISO japonesa y se comparó byte por byte con A09AQ. Todo fuera de los cuatro intervalos coincide con A09AP.

## Vídeos de la Asamblea Oscura
Pendiente de reproducción en la ruta original con la partida normal del usuario. En la ISO japonesa y A09AP, las rutinas nativas de reproducción MPEG, construcción del nombre MOV y transición al estado movie coinciden. A09AP ya validó los nueve PMF a nivel de estructura/PTS y el reproductor nativo local mediante alias para los anuncios. El usuario confirma que en PPSSPP 2.x Android los anuncios se cortan, pero no la introducción; la ISO japonesa sí los ejecuta completos. No se declara corregida esta regresión en A09AQ y no se aplican modificaciones especulativas al reproductor.
