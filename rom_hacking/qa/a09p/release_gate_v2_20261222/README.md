# Adenda de QA — tres incidencias adicionales 22/12/2026

Conserva la auditoría previa y el historial A09P. El nuevo control de cierre añade tres categorías tanto a ISO como a cada EDAT: adell_title, visual_language y font_baseline. 14 familias ISO + 9 × 18 DLC = **176 comprobaciones mínimas** (no todas las escenas). Las tres incidencias siguen abiertas a nivel de ejecución; no se ha producido una nueva versión jugable.

## AD-01 — números al lado del título de Adell
En la captura 1000035116 el usuario observa dígitos en el HUD junto al nombre y clase. Separar del problema de recorte de otros nombres. Comparar el campo con la referencia original, posición/valor, variable/formatos y ruta de dibujo; probar varios personajes y valores. No ocultar el número indiscriminadamente sin determinar si es un dato legítimo o una lectura de un campo erróneo. El guard exige numericFieldTrace y cero unexplainedValues, overlaps y outOfBounds, además de evidencia comparativa.

## VIS-01 — imágenes en japonés, DLC
La búsqueda de cadenas en el máster no detecta texto convertido en píxeles. Inventariar todos los recursos gráficos físicos y reutilizados, las paletas y variantes de cada EDAT; anotar ID/atlas/escena y diferenciar texto visible de decoración o símbolos que deban permanecer. Revisar texturas locales y heredadas en las 18 copias y cinco variantes documentadas. Las capturas específicas de esas imágenes aún no identifican su archivo. No generar gráficos mediante IA; no sustituir indiscriminadamente material aprobado. El guard exige inventario gráfico completo y cero recursos textuales sin revisar, residuos JP/EN no autorizados y variantes sin correspondencia.

## FONT-01 — mayúsculas con diacríticos más bajas
El historial A09M confirma estáticamente el hallazgo: las siete letras Á É Í Ó Ú Ñ Ü tienen el mismo cuerpo de 12 filas que A E I O U N U, pero la base está en y=13 en vez de y=12; delta de +1 píxel nativo. Antes de A09M el cuerpo era de 9 filas, por lo que no hay que regresar a esa solución. Fuente: `rom_hacking/qa/a09m/QA_FONT.json` y su README (FontB0001.txp, ISO y variantes DLC). A09N–A09P no declaran nuevas modificaciones de fuente.

El criterio correcto es mismo cuerpo, avance horizontal y línea base en píxeles renderizados, con diacrítico completo y sin recorte. Una celda de 14 filas y cuerpo de 12 no permite solucionar todo simplemente desplazando los píxeles si el acento sale de su caja: se debe respetar el espacio superior y las métricas verticales/posicionamiento del dibujante. El analizador usa medidas reales (incluido el desplazamiento que aplique el renderizador); no se está aplicando una corrección de textura. Deben verificarse las siete letras en cada variante y las comparaciones con minúsculas y líneas adyacentes.

## Pruebas
`node test_release_gate.mjs`: pasan los ensayos sintéticos previos y los nuevos casos: siete bases correctas, siete bases desplazadas, marcas recortadas, ausencia de identificación de número e inventario gráfico incompleto. `QA_BASELINE_HISTORICA.json` conserva las siete medidas verificadas en el informe histórico, sin divulgar recursos. La validación estática no reemplaza la evidencia PPSSPP.

Persisten todas las incidencias de sonido y de interfaz de los controles anteriores. No se cambia el máster, original JP, ISO, DLC ni imágenes aprobadas en este avance.
