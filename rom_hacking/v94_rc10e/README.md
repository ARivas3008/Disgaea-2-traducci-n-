# V94-RC10E — Índice de intervenciones multirregistro

Continúa RC10D. Candidata diagnóstica separada, no actualización acumulativa RC08.

- Cinco registros: evento 101 y cuatro claves pendientes (CM110, CM210, EXTRA, CM121). Doce spans; nueve de los cuatro bloques nuevos.
- Los registros CM110, CM210 y CM121 tienen trece copias exactas cada uno; EXTRA tiene una. La auditoría de originales comprobó coincidencias completas en límites reales de registro, mismo evento e índice y ausencia de coincidencias adicionales como subcadenas. No son cuarenta claves maestras nuevas.
- Tabla residente de 32 bytes por entrada; referencia al registro exacto, longitud del registro, cursor inicial, incremento de retorno, posición y longitud de disco, FNV-1a y terminador. El código comprueba límites de RAM y coteja todo el registro antes de iniciar I/O. Búfer común de 2048 bytes; los bytes de la traducción se leen desde disco. Los terminadores 02/03 se conservan; 09 se habilita exclusivamente si el número de páginas permanece idéntico al original.
- El tutorial de armería conserva seis páginas en su primer span (17 filas españolas). No modificar palabras, métricas, fuente ni tamaño de letra.

## Reproducción

Con la ISO japonesa original, el ELF descifrado original y el START RC04 exacto (véase RC10C):

```sh
python rom_hacking/v94_rc10e/build_cross_probe.py ORIGINAL.iso EBOOT.ELF RC04_START.LZS RC10E.iso --diagnostic
```

El compilador fija el hash Git del maestro, comprueba los registros, sus copias, los textos japoneses y el perfil RC05. Se ejecutó localmente el generador MIPS exacto cuyo blob coincide con el publicado y una construcción equivalente de la ISO; queda por ejecutar el envoltorio completo desde un checkout.

## Validación y límites

Se ejecutó el código máquina generado en un intérprete independiente de instrucciones MIPS con respuestas modeladas de los servicios PSP. Las doce entradas redirigen y restauran exactamente; se comprobaron los bytes del búfer, registros y HI/LO. Cinco fallos inducidos (apertura, seek, lectura corta, checksum y cierre) conservan el cursor original. No son pruebas de PPSSPP. La candidata RC10D continúa en QA de ejecución; RC10E no tiene validación visual todavía.

La búsqueda es lineal con copias originales residentes y un único contexto activo; no es el índice definitivo masivo. No mezclar RC08 (1035/1704 estáticos) con esta sonda ni publicar ISO/ELF comerciales. No se incrementa cobertura acumulativa. Próximo paso: verificar RC10D/RC10E en PPSSPP, resolver la convivencia de los dos motores y diseñar índice escalable para los 669 pendientes; menús, controles y DLC siguen sujetos a pruebas específicas.
