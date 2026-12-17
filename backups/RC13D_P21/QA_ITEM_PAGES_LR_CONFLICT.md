# Auditoría L/R para paginación de objetos

EBOOT extraído del VCDIFF A08J mediante lectura de ventanas; 3717568 bytes; SHA-256 comprobado b940303efed06d50d8f9a0680e6e98cb909d4c57035d19a361f6f0258412992c. Desensamblado local con llvm-objdump.

- 0x0891830c llama a 0x08852c60 (lista de compra, ocho filas); este llama a 0x08852698. En 0x088527c8 y 0x0885281c consulta los botones lógicos 8 y 9 respectivamente; con a4 habilitado (s1=0, procedente de t0=0 en la llamada de tienda), las rutas 0x088527ec y 0x08852840 restan/suman el número de filas visibles a la selección. Preservar navegación rápida L/R. La correspondencia con L/R se sustenta además en las comprobaciones de máscaras 0x100/0x200 y botones 8/9 en la pantalla de prueba.
- En el estado 2 de compra, iniciado por Triángulo, las consultas 0x0891877c y 0x0891880c también participan en navegación; no interceptar ahí.
- 0x08912724 traduce IDs lógicos mediante tabla en RAM 0x08cd1ff4 y consulta estados en 0x089ddb38. 0x089126e0 borra estados de múltiples botones: no consumir indiscriminadamente.
- Propuesta no integrada: combinación simultánea L+R, detectada antes de la navegación rápida, solo en lista de objetos con descripción de dos páginas; preservar pulsaciones individuales, bloquear repetición por mantenimiento, reiniciar página al cambiar selección. Comprobar remapeo y evitar activación involuntaria al pulsar botones escalonadamente. No se ha demostrado que la combinación esté libre en todos los consumidores ni probado PPSSPP. Sin modificaciones de EBOOT ni nuevo xdelta.
