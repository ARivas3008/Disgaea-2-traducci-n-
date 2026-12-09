# RC12P — prueba conjunta de todas las capas gráficas recuperadas

Fecha: 2026-12-09. Estado: PASS binario de 20 recursos gráficos en una misma copia diagnóstica; BLOCKED en ejecución y acumulativo completo.

## Recuperación y trazabilidad

Se volvió a inspeccionar la rama rc12p-nombres-integracion: engine.go blob 4e4dbeafd13d45e64a08e426b32e6ca7d7376eed; names_overlay.go 352f2edb3c05de494e59f2441524526eecd6ef71; chapter_overlay.go 3afd608a62b38764f63612d331c51b377c381f62; assets/names_rc12p.json 2b0b353d42e6bc651ee69670e310e1163fea45b5. El flujo llama base, fuente, 19 gráficos sin names y applyNamesISO antes de DLC. assets/manifest.json y assets/base.d2p.gz siguen devolviendo 404. No se ejecutó runPatch completo.

Se recuperaron los archivos de transferencia histórica Disgaea2_RC12F_transfer_recuperacion.txt (443451 bytes, 45 registros, 20 históricos y 20 nuevos) y Disgaea2_RC12F_reference_transfer.txt (3166989 bytes, decodifica el actualizador gráfico cuyo SHA256 es c2838c3f0dfbee9aef4fff5e6831c036937a45d3501691d8e2f36076054863c3; no es el parcheador completo). Se cotejaron los rangos con chapter_overlay.json (blob e22cd4dbb5510da887af06bdd0945ea25df0c110); el registro del prólogo definitivo coincide exactamente con el manifiesto aprobado local cuyo SHA256 es 5840a3beccc25b54fad56654e9392089eba817bc5d48c23afc7aecf8dad8b3a8.

## Reinserción real conjunta

Se aplicaron los 20 XOR a los rangos auténticos del prefijo JP: se reemplaza solamente el registro provisional de name.txp con el delta directo RC12P, y el prólogo histórico con RC12F. Preimagen y destino de cada rango comprobados por SHA-256, descompresión y longitud comprobadas, escritura y lectura posterior. Se reutilizó la copia diagnóstica RC12P con ELF original descifrado y bloque MIPS de 236 bytes modificado. No se instaló ni recuperó el ELF narrativo RC11O. Se verificó SHA de todos los intervalos externos a los 20 rangos gráficos y la extensión EBOOT: idénticos al prefijo original. No se rellenó la ISO ni se modificó audio.

- Copia diagnóstica conjunta: 717085268 bytes, SHA256 12ae8a4fd66f9d5b5c1b9d773b7023f711191c7f69830c697227a8685745cacc.
- EBOOT diagnóstico: b65c0a03c77650282bdd5fe728344432c7f4d5d16ec683e34b6559affce40fcd.
- name.txp RC12P: e6d75cafd2c788c439b30fe1c0b930d7760adc820720eac6336f885053f50026.
- Prólogo RC12F: b42fcd5829a0f24c9e4143a22cf490d41a1ad746fd3b7cf73eeeff128d086d36.
- FIN: 7c5d02fd645fc5e3305ce7e37be24bae0f0b8c2b2bbfda2b31b7aa96bc91d6d0.
- 17/17 carátulas coinciden con destino de manifiesto; 20/20 rangos totales PASS. La reinserción se realizó mediante Python de QA, no mediante runPatch ni applyNamesISO completo (la función Go rechaza ISO incompleta por diseño).

## PPSSPP

Ejecución real de la copia conjunta en PPSSPP 1.20.4, Xvfb 960×544, software GL, audio SDL dummy, configuración independiente. Log observado:
```
26:02:146 Core/System.cpp:634 N[BOOT]: PPSSPP v1.20.4
26:02:477 user_main    N[BOOT]: UI/EmuScreen.cpp:391 Booted /tmp/rc12m_integration/rc12p_all_graphics_diagnostic.iso...
26:02:528 user_main    E[FILESYS]: FileSystems/ISOFileSystem.cpp:252 File '/PSP_GAME/USRDIR/SOUND_01_JP.DAT' starts or ends outside ISO. firstDataSector: 319696 len: 199557121
26:02:528 user_main    E[FILESYS]: FileSystems/ISOFileSystem.cpp:252 File '/PSP_GAME/USRDIR/SOUND_02_JP.DAT' starts or ends outside ISO. firstDataSector: 417152 len: 16385
26:03:950 Ss PlayThrea E[MEMMAP]: Core/MemFault.cpp:330 Bad memory access detected! 0a00004c (0x7f730a00004c) Stopping emulation. Info:
```
El control JP truncado sin modificar de QA_GO_Y_PPSSPP.md reproduce esos mismos errores. Faltan 137274796 bytes de la ISO esperada de 854360064. No se llegó a las escenas; no se demuestra ausencia de recortes/oclusiones. Se cerró PPSSPP al terminar.

## Capas no recuperadas y límites

Narrativa base 1584 claves históricas, renderizado proporcional/paginación, fuente RC11T, sistema/menús y DLC 18 archivos no se incluyen ni se certifican en esta copia. El delta base y manifiesto siguen ausentes; la transferencia del actualizador gráfico no incluye esos datos. El antecedente de validación visual aislada del prólogo permanece válido para esa prueba histórica, no se cuenta como nueva evidencia acumulativa. No se declara una nueva aprobación ni se integra la rama de desarrollo en la canónica. No se distribuye ISO o ELF. release_allowed=false.
