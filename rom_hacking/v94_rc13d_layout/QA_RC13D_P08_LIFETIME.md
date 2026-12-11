# RC13D-P08 — Auditoría preventiva del ciclo de vida textual

Base ISO completa P07: 3f0615a28386c9294805eec78f4bf6fb0c9884f6a0aad4057c35a79283c1955e. EBOOT: 339c6f99f38c5d66c0b33b67f2645e530add594f2b6e7889aab064e63fcc17f1.

## Verificación real de recursos
Banco narrativo efectivo: 10529 filas de 128 bytes en offset ELF 0x241800. Se comprobó cada marcador 01 7f 1d, NUL y relleno, y se recorrió ASCII y pares F0 sin dividir caracteres. Máximo expandido 100 bytes más terminador, capacidad 112. En los 35 miembros de SCRIPTPACK y talk00 del START (35 miembros totales) se validaron 49712 referencias 01 7f 1a, 10418 IDs distintos, máximo 3 tokens adyacentes. En cada uno de los 18 DLC P07 completos se comprobaron 2510 referencias de talk/script de START; 45180 ocurrencias físicas, 1993 IDs distintos por archivo. Cero referencias fuera de rango o mal formadas en estas comprobaciones. Esto no incluye todas las cadenas directas, otros bancos, comandos mixtos ni todos los renderizadores. La fila 4106 contiene "paliza!" y su token exacto aparece una vez en talk11_jp.dat offset 0x20448; no se observó en los START DLC auditados. No eliminarla: pertenece al guion.

## Riesgo de ciclo de vida
La tabla residente en 08d3fbe0 contiene 16 entradas de 12 bytes: contexto propietario, puntero de continuación, puntero al NUL. Scratch de 16*128 en 08d3ff00. Selección nativa 08d3fa90..08d3fadc compara propietario s2, recuerda primera entrada libre, y salta a ruta original 08d3f9c8 si no queda ninguna. Finalización 08d3fb04..08d3fb50 libera propietario solo si coinciden contexto y puntero a NUL; restaura cursor de continuación en contexto+0x1d2b0. P04 (diez stubs) escribe NUL en los offsets de filas 0x3874,0x38e4,0x3954, sin invalidar directamente tabla de propietarios. No se demuestra que un camino real omita finalización, ni que esto cause paliza.
Se ejecutaron las instrucciones reales de los dos fragmentos MIPS con memoria sintética y delay slots, deteniéndose antes de las llamadas de E/S: asignación, propietario distinto, cursor distinto, finalización normal, ocupación de 16 propietarios abandonados y reutilización de dirección. La ocupación artificial de 16 registros provoca fallback en la selección del 17.º. La misma dirección selecciona la entrada anterior. Estas pruebas no son gameplay.
Modelo preventivo: tras identificar un cierre/cancelación real y un cursor nuevo autoritativo fuera del scratch, invalidar únicamente los tres campos del propietario que termina; preservar otros contextos. Modelo probado: libera un slot, conserva las otras 15 entradas, rechaza un nuevo cursor que apunta a scratch. No insertar indiscriminadamente en cambios de página: pueden necesitar la continuación. No se aplica parche nativo sin confirmar el contrato de las transiciones.

## Regresión obligatoria
1. Hospital -> combate: registrar dirección que suministra paliza y propietario, cursor, ID de fila y elemento de dibujo antes/después; comparar texto esperado. Repetir sin visitar hospital como control.
2. Páginas 3->1, 3->2, 1->3; cierre temprano, avance rápido, cambio interlocutor, selección y cancelación.
3. Repetir aperturas/cierres más de 16 veces; comprobar propietarios activos, no solo ausencia visual.
4. Enciclopedia: alternar páginas y personajes, fallos de lectura; ninguna descripción antigua debe aparecer.
5. NPC, inventario, combate, regreso a aldea, guardado nativo y carga; con DLC activos y sin ellos.
6. ISO íntegra, audio habilitado y capturado. No borrar palabra, omitir recursos, cambiar tipografía ni imágenes/vídeos para ocultar defectos.

Estado: auditoría estática y pruebas de fragmentos MIPS completadas; prevención nativa y reproducción exacta del síntoma pendientes. P07 no modificada. runtime_certified=false; release_allowed=false.
