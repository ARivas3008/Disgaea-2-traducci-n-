# A09Y — regresión de efectos (SFX)
 
Base acumulativa: A09X. Aplicar el XDelta completo a la ISO japonesa original (SHA-256 en QA_A09Y.json). Conservar el ZIP DLC A09X; esta revisión solo cambia los argumentos del cálculo de la memoria dinámica al arranque, no los bancos de sonido ni los textos/gráficos.
 
## Causa y solución
La reserva del pool fijo `dg` calculaba el espacio usando el fin del programa anterior a la expansión de los segmentos de la traducción. El IP de la rutina es 0x08814008. A09X carga hasta 0x08d4aebc, pero la rutina continuaba calculando desde 0x08d3f800. El pool ocupaba 0x1203000 y la creación de Ss PlayThread fallaba con NO_MEMORY (stack original: 81920 bytes). El límite ahora se deriva del máximo final de PT_LOAD; el redondeo a páginas original libera 0xb000, restaura la reserva del sistema y ajusta coherentemente el límite de su allocator. No se redujo el tamaño de pila de ningún hilo ni se modificó ningún banco de sonido.
 
## Evidencia
Prueba comparada de arranque real en PPSSPP 1.20.4: JP y A09O crean el hilo; A09X falla; A09Y lo crea con éxito y vuelve a enviar bloques por el canal SFX. Los dos bancos son idénticos a la ISO original. El XDelta acumulativo se decodificó de forma independiente y la ISO resultante coincidió byte a byte con la candidata probada. La prueba registra llamadas de HLE con salida SDL dummy; no certifica escucha humana, efectos individuales ni una batalla completa. No se modificaron los DLC. Arrancar desde cero y cargar un guardado normal, no restaurar un savestate creado en A09X.
 
Los archivos binarios de usuario no se publican en este repositorio; solo código de corrección y evidencia técnica. El XDelta acumulativo se entrega en la Biblioteca del proyecto.
