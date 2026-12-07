# V94-RC10I — Reconstrucción y coexistencia acumulativa

Candidata diagnóstica real: SHA-256 9e64f21dbe4cf6d40ecbb2ec1a5cea4d0468016a31afd6b971626f164cf8dd25. Se ejecutó el reconstruidor RC10H con los 32 archivos verificados por SOURCE_LOCK y los originales locales. Todos los checkpoints históricos coincidieron. RC08 conserva exactamente sus 3776 filas, SCRIPTPACK y START alineado. Auditoría de 1009 claves base y 26 DLC por hash de registro: sin discrepancias. Cuatro claves nuevas (nueve intervenciones, cuarenta copias base) instaladas estáticamente. Total 1039/1704; las cuatro escenas nuevas todavía no están certificadas en PPSSPP.

## Reproducción local

```sh
python rom_hacking/v94_rc10h/rebuild_all.py ORIGINAL.iso EBOOT.ELF DLC_JP --work SALIDA --diagnostic
python rom_hacking/v94_rc10i/align_dlc.py SALIDA/extended/DLC SALIDA/DLC_aligned SALIDA/DLC_alignment_QA.json --diagnostic
```

El primer comando genera RC10H_combined_diagnostic.iso, nombre histórico del archivo local que corresponde a RC10I. No distribuirlo. El flujo .github/workflows/rc10-source-bundle.yml facilita recuperar las fuentes fijadas sin transportar ROM, ELF ni recursos originales.

## QA

- QA_CUMULATIVE.json: reconstrucción completa, hashes, coexistencia y prueba aislada.
- QA_CUMULATIVE_RUNTIME.json: tres cuadros anteriores correctos en la ISO acumulativa real, sin doble sustitución ni errores del lector. El nuevo motor se validó en una sonda de coexistencia, no en las cuatro escenas nuevas de esta candidata.
- QA_DLC_ALIGNMENT.json: 18 EDAT alineados y reversibles; preservación estática de 26 bloques.
- NARRATIVE_INTEGRATION_INVENTORY.json: 1035 claves anteriores preservadas, 4 nuevas instaladas estáticamente, 665 pendientes.
- build_alignment_fixture.py y fixture_overlay.py: sonda de dos motores y comparación de alineación; construcción local equivalente ejecutada, wrapper completo no ejecutado.

Siguiente objetivo: ejecutar los cuatro bloques recién instalados (en particular el tutorial de seis páginas), comprobar los DLC y continuar con menús y controles dinámicos. No declarar certificación global ni distribución. La base canónica y las correcciones editoriales históricas permanecen intactas.
