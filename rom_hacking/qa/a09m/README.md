# A09M — FontB, cuerpo de mayúsculas acentuadas

Base acumulativa A09L, ISO original japonesa ULJS00183.

- Inspección del atlas indexado: A/E/I/O/U/N tienen cuerpo de 12 filas (y=1..12); Á/É/Í/Ó/Ú/Ñ/Ü tenían 9 (y=4..12). La receta anterior había comprimido el cuerpo para dar espacio al diacrítico.
- Copia exacta de los índices de color del cuerpo no acentuado, sin escalado, engrosado ni cambio de ancho. Dos filas de diacrítico y doce de cuerpo en la celda nativa 14×14. El cuerpo queda una fila más abajo (y=2..13) que las mayúsculas normales: limitación explícita del diseño experimental estático; no se alteró el renderer.
- FontB0001.txp: siete celdas modificadas. FNT, FTD, CLUT y otras celdas byte/píxel idénticas. Sin cambios en texto, EBOOT, PMF ni offsets de START/ISO/DLC. Sin IA generativa.
- Los 18 DLC A09K tenían los mismos glifos: se reintegraron las siete celdas en cinco variantes binarias; se conservaron tamaños y demás miembros.
- ISO y xdelta reconstruidos y cotejados byte por byte; ZIP comprobado y EDAT descomprimidos. Prueba visual en PPSSPP de las siete letras aún pendiente; no se certifica como estable.

Reproducción desde este directorio: disponer de A09L.iso, ../JP.iso y A09L xdelta + DLC A09K en inputs; compilar `g++ -O3 -std=c++17 ../a09d/exact_lzs.cpp -o exact_lzs`, ejecutar `python build_a09m.py`, luego `python compose_delta_m.py`. Dependencias auxiliares de a09e y ../inspect_iso.py. No se incluyen imágenes ni archivos comerciales completos.
