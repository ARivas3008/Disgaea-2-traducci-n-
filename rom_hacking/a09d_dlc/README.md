# A09D — DLC sincronizados (candidata experimental, 2026-12-18)

18 EDAT / 5 variantes. ISO original JP ULJS00183 SHA-256 `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`; ISO A09D destino `716d1918cdbbfe3631b6a689c52f4314ea39ed59b36c78f7495bf1461e61a2c0`. Xdelta acumulativo A09D SHA-256 `7808bff889221c3e89c0d01f0defab453d864707382d574aad48d3e2dc8d7da5`, 87 031 527 B. Recuperación autorizada: [A09D xdelta](https://chatgpt.com/library?file_id=libfile_5751210d1ad48191807f36df94c1f245&account_id=personal), [fuentes A09D](https://chatgpt.com/library?file_id=libfile_8cb877d85e988191ae233d16d9b27bb1&account_id=personal), [fuentes y deltas previos P15Z](https://chatgpt.com/library?file_id=libfile_8be02861e468819196d1013f95d50217&account_id=personal). No se publican EDAT completos ni ISO.

## Reconstrucción reproducible
Extraer de las fuentes anteriores la carpeta assets (manifest.json, cinco dlc_*.d2p.gz, cinco font_dlc_*.d2p.gz, system13_plan.json.gz, bank14_plan.json.gz, layout16_plan.json, compact21_plan.json) en este directorio. Compilar con g++:
```sh
g++ -O3 lzs.cpp -o lzs
python3 patch_dlc.py /ruta/DLC_ORIGINALES /ruta/P21
python3 sync.py /ruta/ORIGINAL.iso /ruta/A09D.iso /ruta/DLC_ORIGINALES /ruta/P21 /ruta/DESTINO
python3 rar_store.py /ruta/DESTINO /ruta/DLC.rar
```
Se reprodujeron los cinco hashes P21 fijados por los planes históricos; la segunda ejecución de sync.py produjo el mismo manifiesto byte a byte. La recompresión LZS se verifica mediante decodificación completa, conserva el directorio y las extensiones específicas de START, y deja intactos los otros miembros del NISPACK. Se trasladaron las 1105 entradas del banco común, FontB0000, sys2, WISH2 y tres bloques ANM compartidos por identidad de preimagen, además de 73 registros de char.dat con original común. Los recursos específicos del DLC permanecen con su traducción anterior. No reemplazar START completo; no confundir candidatos con certificación total.

## QA
- Los 18 originales coinciden con los hashes de las cinco variantes.
- PPSSPP 1.20.4 Linux: arranque con los 18 archivos instalados, lectura registrada de 18 rutas EDAT, pantalla Empezar/Continuar/Opciones en español. Carga de copia de una partida completada en el diálogo de guardado de PPSSPP; no se guardó el juego. No se verificaron las 120 escenas DLC individualmente ni PSP físico.
- A09D conserva MOV00 reparado: 110,361 s hasta sceMpegFinish en prueba histórica sin DLC.
- PARAM.PBP: el archivo localizado no coincide con el SHA histórico; se excluye y no se modifica el archivo del usuario. El arranque probado funcionó sin él.
- RAR4 real (método almacenado), 21 archivos verificados con libarchive por SHA-256. SHA-256 del RAR privado: `4e27e003628993818b74f8275d82600f0459a2d59a12fa60e7f0d83492f2e094`.
- Instalación: cerrar PPSSPP; copia de respaldo de PSP/GAME/ULJS00183 y PSP/SAVEDATA; reemplazar los EDAT, volver a iniciar desde la ISO A09D sin estados rápidos anteriores.
- No se modifica el punto canónico aprobado; candidata para pruebas del usuario.
