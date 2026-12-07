# V94-RC10B — Sustitución por intervención desde disco

Continuación de RC10A. El código local y el blob Git 25a4b93d72df5041ea64387b56fde7eb9f35eee6 coinciden. La ISO de diagnóstico se construye a partir de la ISO japonesa y el ELF original descifrado:

```sh
python rom_hacking/v94_rc10b/disk_cursor_probe.py ORIGINAL.iso EBOOT.ELF RC10B_DISK.iso --diagnostic
```

El registro original del evento 101, índice 920, se coteja byte a byte. Al alcanzar el desplazamiento 85, el enganche lee 34 bytes desde la cola no residente del EBOOT (0x1c0000), comprueba desplazamiento de lectura, longitud, cierre y FNV-1a; solo tras el éxito cambia el cursor a un búfer acotado. Al alcanzar su final recupera el desplazamiento nativo 117 y el terminador 02. El fallo de lectura vuelve al cursor original. El banco no se precarga: el búfer inicial está vacío. SCRIPTPACK y START_JP conservan sus SHA-256 originales.

## Validación

PPSSPP 1.20.4: 1 lectura válida, 1 redirección, 1 restauración, 0 errores de lectura y 0 cancelaciones. Los 34 bytes leídos en RAM coinciden con el SHA-256 del banco. Se observaron las dos filas del diálogo de prueba y la siguiente intervención. No se observaron mensajes de memoria inválida o falta de asignación en el log. Consultar QA_DISK_RUNTIME.json y QA_RUNTIME.json de RC10A. Las capturas locales están identificadas por hash.

## Siguiente fase

- Reutilizar el maestro V90-P09, la corrección RC06 y la codificación y fuente RC04–RC05 para una intervención española, conservando la paginación proporcional.
- Generalizar el índice por identidad de registro y cursor, sustituir la copia residente de prueba por un mecanismo escalable y comprobar que los registros de RC08 no sufren regresiones.
- Probar varias páginas, contextos simultáneos, errores de lectura inducidos, controles y DLC.

La prueba está limitada a un grupo japonés dividido en dos filas para aislar el mecanismo. No incorpora la fuente española ni sustituye la candidata acumulativa. Sin nuevas claves integradas: 1035/1704 estáticos; no distribuir. No se publica ISO ni ELF del juego.
