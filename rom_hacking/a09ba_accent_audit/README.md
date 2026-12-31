# Auditoría de línea base de mayúsculas — A09AZ

Auditoría read-only de A09AZ. Los cuerpos de ÁÉÍÓÚÑÜ son idénticos a sus mayúsculas sin diacrítico, desplazados +1 en Y en la celda. El hook de A09S conserva una corrección de -1 Y a exactamente siete códigos F0. Prueba de instrucciones MIPS reales: 65 536 códigos; los otros 65 529 no cambian. A escala 1:1 la línea base queda alineada. Todas las celdas acentuadas tienen tinta en la fila superior: no desplazar el bitmap porque se perderían píxeles.

No se modifica ISO ni DLC ni se crea parche: la corrección ya está en A09AZ. No se certifica una escena en PPSSPP, otras escalas o recursos específicos. Si hay un caso visual concreto, investigar esa ruta de dibujo.

Ejecutar: `python rom_hacking/a09ba_accent_audit/audit_a09az_accents.py /ruta/A09AZ.iso`.
