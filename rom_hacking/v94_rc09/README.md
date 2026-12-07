# RC09 — Despacho por intervención (modelo de referencia)

Continuación acumulativa de RC08, sin cambiar el maestro ni los binarios anteriores.

El analizador verifica el SHA del cuerpo nativo y el cursor exacto, identifica filas CP932, conserva fronteras opacas, separa opciones de selección y asocia símbolos a sus bytes originales. El despacho de referencia devuelve las páginas españolas y el cursor de continuación; todavía no existe un hook MIPS que lo llame. No ejecutar el resultado de la simulación como si fuera un registro nativo certificado.

## Resultados sobre archivos originales del usuario

- 669 pendientes inspeccionados; 13.006 filas y 4.631 huecos opacos identificados en los registros con correspondencia completa.
- 33 planes de referencia: 27 menús, 4 diálogos, 2 alineaciones con revisión editorial. 134 tramos; simulación que comprueba los bytes de acción y terminadores conservados.
- 248 bloques con 611 ocurrencias de control enlazadas exactamente (184 base y 64 DLC). No se ejecutan todavía.
- 388 bloqueados. Se mantienen 1.035 bloques estáticos RC08; ningún bloque adicional se considera integrado.
- 7 pruebas unitarias locales superadas. No hay nueva ISO ni pruebas nuevas en PPSSPP.

## Reproducción
Desde el repositorio con Python y numpy, proporcionar los originales japoneses extraídos, incluidos los 18 EDAT y PARAM.PBP:

    python rom_hacking/v94_rc09/runtime_overlay.py SCRIPTPACK.DAT START_JP.LZS DLC_JP QA_RC09_FULL.json
    python -m unittest discover -s rom_hacking/v94_rc09 -p "test_*.py"

El informe completo se genera de nuevo con hashes y referencias por intervención. El inventario versionado distingue explícitamente los niveles de avance. No incorporar los registros al motor hasta verificar el hook, los límites de memoria, la semántica de controles, menús y continuidad de páginas; validar FontB alineada antes de promover una candidata.

Preservar la paginación RC05, el banco en disco RC08 y los requisitos AGENTS. La ruta de sustitución en ejecución deberá usar identidad de registro y cursor (no solo ID de evento), comprobar la correspondencia y conservar el flujo original; casos desconocidos permanecen sin reemplazar.
