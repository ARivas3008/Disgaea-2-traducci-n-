# Control de procedencia de A09O / A09M (22-12-2026)

Diagnóstico de entrada, **no parche ni nueva versión**. Es adicional al control A09P de cobertura de ejecución; no reemplaza la base canónica ni modifica ninguna traducción.

## Hallazgos medidos

- XDelta A09O recibido: 88 790 949 bytes; 207 ventanas VCDIFF estructuralmente consistentes; 200 referencian la fuente. Ninguna lleva checksum de ventana. Los rangos referenciados caben en el tamaño de la ISO japonesa declarada en el ZIP (854 360 064 bytes). El tamaño objetivo declarado es 864 159 744 bytes. No se ha decodificado el parche ni comprobado la identidad de fuente u objetivo.
- DLC A09M recibido: 18 nombres exactos, CRC ZIP correcto, cinco grupos de contenidos idénticos (5, 4, 4, 4, 1). Los 18 hashes difieren del manifiesto histórico A09P. Por tanto **no se pueden mezclar los resultados de QA A09P con el ZIP A09M**. No se deduce que las copias sean defectuosas solo por igualdad de hash; corresponde evaluar las variantes y el comportamiento.
- No se han ejecutado PPSSPP, reinserción, comparación de textos en juego ni correcciones de la ISO/DLC. Ninguna evidencia disponible certifica eliminación de errores de espaciado, japonés residual, fuente, nombres o BGM.
- `xdelta3` no estaba disponible en el entorno observado. El auditor solo lee metadatos y fronteras de secciones, no reemplaza un decodificador.

## Reproducción

Python 3, solo biblioteca estándar. Usar los archivos aportados localmente, sin publicar recursos del juego.

```sh
python audit_inputs.py --delta RUTA_XDELTA --dlc RUTA_ZIP --source-size 854360064 --historical RUTA_MANIFIESTO --out audit.json
python -m unittest -v test_audit_inputs
```

`--historical` es opcional; sus hashes son declarados por un manifiesto previo, no comprobaciones de su contenido. `--source-size` limita rangos, no verifica identidad. La validación estructural no ejecuta instrucciones VCDIFF ni demuestra que el parche pueda aplicarse. La ausencia de pruebas bloquea la distribución; no se atribuye una etiqueta de release.
