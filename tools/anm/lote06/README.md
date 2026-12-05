# ANM06 — Cierre parcial y auditoría de uso
Fuente: ISO ULJS00183 v1.02, SHA256 exacto en QA.json. No se ejecutó PPSSPP.
- 55.166 rectángulos en 1.396 bloques: todos aparecen en composición y en algún rango de registros de fotograma. Esto no demuestra que todos se reproduzcan en juego.
- 2.808 excepciones de la hipótesis ANM05: 246 alternativas únicas por límites (no certificadas), 1.598 ambiguas, 964 sin candidato local (769 sin textura con dimensiones suficientes, 195 con textura candidata pero sin banco compatible). No se descartan.
- 85 referencias de composición de CULPABLE, FIN, DIFICULTAD, Asamblea y START69 catalogadas con valores de transformación crudos. No se certifican orden, temporización, pivotes ni render final.
- Asamblea: conserva 4 votos ANM05 y añade APROB/RECHAZ + ADO (fragmento compartido), y placa ASAMBLEA OSCURA. Composición provisional. 15.874 índices nuevos; 4.316 anteriores conservados. Fondo de placa restaurado con color de su propia CLUT; tipografía aproximada. Combate: FIRE! -> ¡FUEGO!, LOCK-ON -> FIJADO; 508 índices; mismo índice de tinta en bancos rojo/verde, sin editar otras celdas. Recompresión de ambos LZS a tamaño original.
- START69: delta acumulado ANM05 aplicado al miembro original, 1.753 bytes decodificados distintos. Recompresión localizada de 4.263 bytes, con contexto de 254 bytes y verificación de descompresión completa; otros 20 miembros idénticos. No incluye FontB ni Visual 05.
- Acumulado ANM03–06: 52 rangos, 49 anteriores idénticos, uno reemplazado (Asamblea), dos nuevos (combate y START). Aplicación y reversión completas sobre copia ISO verificadas por SHA256. No distribuir ISO.
- Los titulares de atlas 239/470 conservan cabecera japonesa por dificultad de restauración sin alterar arte; NO DATA pendiente de clasificación contextual. Créditos: faltante delta heredado. Las composiciones anteriores siguen provisionales, no se certifica el motor.
## Reproducción de auditoría
Extraer REFERENCIAS_RECTANGULOS.tsv del ZIP ANM05 si no existe.
python tools/anm/lote06/auditar_uso.py original.iso REFERENCIAS_RECTANGULOS.tsv salida_auditoria
La función audit fue ejecutada localmente con el extractor previo cargado; los 3 TSV regenerados coinciden byte por byte. CLI de clon no ejecutado.
## Aplicar parche
python tools/aplicar_parche_visual.py original.iso salida.iso --patch parche_ANM03_06_acumulado.json
Usar ISO original; no aplicar sobre acumulados previos, ni sobre FontB, Visual 05, DLC02 o narrativa. El aislado también parte del original y contiene la versión ampliada de Asamblea, combate y START. No se ha integrado la totalidad del proyecto. Sin betatesting.
