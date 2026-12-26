# A09AJ — corrección del zombi en Asamblea Oscura

Base acumulativa: A09AI. ISO japonesa original: ULJS00183.

## Diagnóstico reproducido
Se recuperó el bloque de partida normal de 513024 bytes del savestate facilitado y se cargó en PPSSPP 1.20.4, tanto en la ISO japonesa original como en A09AI. El mismo zombi y las clases vecinas aparecían en JP, pero desaparecían en A09AI. El recurso de animación 2030 y su secuencia de vista previa 1001 permanecían intactos. Desactivar la rutina adicional de GE no reparó el fallo.

En una prueba A/B con el mismo estado de A09AI, acortar las tres líneas de descripción restauró las entidades. Una segunda prueba, cambiando exclusivamente la tercera línea, restauró igualmente el zombi y las clases adyacentes. La tercera línea contenía 66 bytes; la versión probada, 56. Se conserva el significado completo (recuperación total al vencer con ataque normal). La mecánica no se modifica. El efecto es compatible con un límite de almacenamiento de texto en esa ruta; no se ha demostrado el tamaño exacto del búfer con una prueba de frontera.

## Activación de la corrección
El binario acumulativo A09AJ contiene un único cambio de texto en EBOOT.BIN, offset 0x192170. Se han decodificado y comparado todas las ventanas VCDIFF; ningún otro byte de la ISO difiere respecto de A09AI. El arranque desde cero se realizó en A09AI y JP; el cambio exacto se probó por separado en el estado de A09AI. No se ha repetido el arranque desde cero de A09AJ.

Se aplica A09AJ directamente a la ISO JP original. No es necesario modificar DLC, partidas ni sprites.

## Reproducir
```
python3 fix_zombie_aj.py JP.iso Disgaea2_RC13D_P21_A09AI_FULL_ISO_Experimental.xdelta Disgaea2_RC13D_P21_A09AJ_FULL_ISO_Experimental.xdelta
```

El script valida hashes, decodifica cada ventana y comprueba que solo cambia ese texto. No requiere un ejecutable xdelta ni contiene una ISO.
