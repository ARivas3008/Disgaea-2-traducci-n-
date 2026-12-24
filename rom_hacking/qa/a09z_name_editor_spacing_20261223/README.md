# A09Z — espaciado de nombres al crear personajes
Base: A09Y. XDelta acumulativo directo a la ISO japonesa original. El nombre conserva su codificación de dos bytes por celda (8 celdas): no se cambian los datos guardados, el teclado, ni las operaciones de edición.
 
El teclado japonés contiene 52 letras latinas de ancho completo (0x8260–0x8279 y 0x8281–0x829a). El viejo camino asignaba 15 píxeles de avance a cada una. La nueva rutina del renderizador FontB reinterpreta esas 52 letras como los glifos latinos nativos, preservando el consumo original de dos bytes. Las rutinas de medición proporcional y kerning usan la misma interpretación. El cursor de la pantalla de nombres usa la anchura acumulada del prefijo y la anchura de la siguiente celda; no se aplica el cambio a kana, dígitos de ancho completo ni otros códigos.
 
## Verificaciones
- 65 536 combinaciones de bytes para cada una de las tres rutinas MIPS (render, medición, kerning); 263 cadenas de prueba en el cálculo nativo de anchura y cursor, sin escritura al búfer de nombre.
- Adell: 75 → 28 px; Rozalin: 105 → 41 px (medidas en la función de ancho del motor, no captura visual).
- 588 bytes de lógica añadida en un nuevo PT_LOAD; el cálculo de reserva heredado de A09Y se actualiza al fin real. PPSSPP 1.20.4 arranca y crea Ss PlayThread con sus 81920 bytes originales. El canal de efectos envía buffers; no prueba auditiva de efectos individuales.
- El XDelta acumulativo reconstruye byte a byte la ISO candidata; solo difiere EBOOT.BIN de A09Y. DLC A09X sin cambios. Prueba visual directa del editor en A09Z aún pendiente: experimental, no se afirma validación completa en partida.
