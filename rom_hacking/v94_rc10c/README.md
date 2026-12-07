# V94-RC10C — Primera intervención española en banco de disco

Sonda aislada que combina RC04, RC05, RC06 y el lector de disco RC10B. No reemplaza la candidata acumulativa RC08.

El START se reconstruyó desde la ISO original con la receta histórica de RC04, sin cambiar los desplazamientos de los miembros; los cuatro hashes FontB y el hash comprimido y descomprimido de START coinciden con RC04. Para reproducirlo, usar `reconstruct_diagnostic.font` sobre START original, sustituir los cuatro miembros de igual longitud y recomprimir mediante `v93_s01/apply_system.encode` con `v93_u03/compress_opt.cpp`. Verificar el hash START 1722392bb16759fc970ba82b80e3e6b4f0f318778841c6590451b27bc1894f99.

```sh
python rom_hacking/v94_rc10c/build_spanish_probe.py ORIGINAL.iso EBOOT.ELF RC04_START.LZS RC10C.iso --diagnostic
```

Se conserva el hook de RC05 en 0x08d3f800 y se mueve el de RC10B a 0x08d40000 en un segmento separado. La primera intervención de Adell (evento 101, registro 920, intervalo 85–117) aplica exclusivamente la corrección RC06. Una fila de 213 px, 61 bytes incluido NUL, 62 bytes incluyendo opcode. Se conserva el terminador original 02. SCRIPTPACK se mantiene intacto. El banco reside en la cola del EBOOT y no se precarga.

Consultar QA_STATIC.json para los hashes, la reproducción local y los límites. El arranque, menú y comienzo del prólogo han sido observados en PPSSPP 1.20.4. La validación del texto español y la restauración en esta candidata se registrarán por separado; no confundir con la prueba japonesa RC10B. No publicar ISO, ELF ni recursos comerciales. No cambiar la cobertura acumulativa hasta probar el motor y su incorporación a RC08.
