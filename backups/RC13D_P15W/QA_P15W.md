# RC13D-P15W — Carteles y concordancia NPC
Base P15V 6747f00ebeb41449669f350ad2641ec0ad1d1fddfcfa93dac38e19295a810f13.
ISO final 05e198d3ee5095793ce686f09b17e0bcc3df72968a21d65b47d78b0bc8964eb8.
## Cambios
Se cotejan 500 registros internos y 396 externos. Se modifican 9 títulos internos y 7 externos únicos: Taro y Hanako sin abreviaturas, Serion como Sacerdotisa demoníaca, Priere como Reina demonio (concordancia con el texto existente), Eleanor y Pram como Profetisa, Dadako como Pequeñina. El guion identifica a Serion como Masked Woman. Las tres nuevas referencias 1636..1638 ocupan filas previamente vacías del banco; límite actualizado a 1639. El resto de los campos y 20 miembros START permanecen intactos.
Diez consumidores de carteles: confirmación de llamada (183 px), envío al almacén (mínimo 159 px; nombre dinámico conserva su medición nativa), ocho cabeceras de una línea con medidor P15V. Se conserva cursor, anclaje y altura. Referencias no inventariadas mantienen fallback nominal. Quedan 52 llamadas nominales directas, 13 próximas a constructores en 80 bytes; no todas son carteles ni esta cifra demuestra flujo de datos. El plan detalla las direcciones.
## Pruebas
21 PASS, 16 SKIP, 0 FAIL. ISO original y hashes de todas las capas verificados; reconstrucción independiente final coincide. Compilación Windows x64 correcta; no ejecución Windows ni PPSSPP. DLC permanecen P14. Correcciones editoriales y visuales pendientes de aprobación. No release definitiva.
## Reproducción
Descomprimir PLAN_P15W.json.gz, p15w_test.go.gz y rebuild_p15w.py.gz en esta carpeta (conservar deltas/), ejecutar python rebuild_p15w.py con el ZIP P15V exacto y un nuevo directorio de salida. El script verifica los cinco SHA de fuente. El log completo de pruebas está en QA_P15W_TESTS.txt.gz. No se distribuyen ISO ni ELF comerciales completos.
