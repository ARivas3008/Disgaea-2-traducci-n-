# A09N — placas de presentadores de SatelliTV

Corrección acumulativa sobre A09M, para aplicar directamente a la ISO japonesa original.
La inspección de ANMPACK detectó 18 variantes físicas de las placas: nueve
todavía contenían caracteres japoneses y nueve estaban localizadas con otra
tipografía. Se normalizaron las 18 variantes (35 placas efectivas):
Usagi, Pleinair y Axel; una variante no contiene placa izquierda.
Se usa únicamente la cobertura de letras latinas del recurso nativo de la
edición USA proporcionada por el usuario, trasladada a la paleta original
japonesa sin generar imágenes, redimensionar los glifos, cambiar alfa ni
modificar otros píxeles. No se publican recursos originales del juego.

## Reproducción local

En este directorio, con Python 3, NumPy y Pillow:
- `../JP.iso`: ISO japonesa original.
- `A09M.iso`: resultado exacto del parche acumulativo A09M.
- `US.iso`: ISO USA PSN original, aportada por el usuario.
- `inputs/`: parche acumulativo A09M y ZIP de DLC A09M.
- Dependencias locales del proyecto: `../a09e/native_b.py`,
  `../a09e/vcdiff.py` y `../inspect_iso.py`.

Ejecutar `python scan_plates.py` para inspección,
`python apply_plates.py` para compilar A09N y
`python compose_delta_n.py` para crear el xdelta acumulativo. Los hashes
y la verificación byte a byte se documentan en QA_PRESENTERS.json y
QA_DELTA.json.

## Alcance y verificación

Las modificaciones quedan limitadas a las regiones de los nombres dentro
de los planos de textura identificados; se mantienen los demás bytes,
las paletas, transparencia, UV, ejecutable, PMF, textos y demás recursos
de A09M. Los 18 DLC A09M se inspeccionaron y no contienen los atlas
identificados. No requieren actualización.

Validación estática y visual de las 18 variantes extraídas, y reconstrucción
completa del xdelta comparada byte a byte. Falta validación de la escena
exacta en PPSSPP. Esta entrega no certifica otros errores reportados.
