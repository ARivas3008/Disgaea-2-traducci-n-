# V94-RC10A — Sonda de redirección y retorno del cursor

Continúa RC09B sin tocar el maestro V90-P09, los binarios acumulativos RC08 ni la corrección RC06.

La traza original ampliada confirma el opcode 01 en el desplazamiento 85 y el opcode 02 en el 117 del registro 920, evento 101. El enganche persistente en 0x08891574 verifica el registro completo byte a byte, redirige al búfer temporal y reanuda el cursor exactamente en el terminador nativo al llegar al final del búfer. No usa el índice de selección como identidad.

La sonda conserva la frase japonesa original, repartida en dos filas en lugar de una, para probar el cambio de longitud sin mezclar problemas de fuente o codificación. No constituye integración española. Utiliza un pequeño registro residente de diagnóstico, no un banco masivo; el paso siguiente es sustituirlo por el índice y lector de disco de RC08.

```sh
python rom_hacking/v94_rc10a/cursor_probe.py ORIGINAL.iso EBOOT.ELF RC10A_PROBE.iso --diagnostic
```

Los datos de prueba se derivan de la ISO original del usuario; no se distribuye el juego ni sus recursos. La sonda no sustituye RC08 y no incorpora el renderer ni FontB de RC04–RC05. Consultar el informe QA para distinguir la ejecución de instrucciones aisladas de las pruebas de PPSSPP. El estado de ocho palabras de 32 bits registra propietario, destino de retorno, número de redirecciones, retornos, último retorno, cancelaciones, última entrada y magia.

Pendiente: validar la redirección real en PPSSPP, adaptar a FontB/RC05 y al banco en disco, añadir múltiples contextos y auditar páginas/menús/controles. No promover la cobertura estática de 1035/1704 ni distribuir esta ISO.
