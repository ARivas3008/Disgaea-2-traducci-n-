# A09AB — revisión gráfica y distribución (23/12/2026)

Base ISO A09AA acumulativa, aplicada sobre la ISO japonesa original. Base DLC A09X, paquete diferencial acumulativo sobre los 18 EDAT A09M exactos (cinco variantes binarias).

- Asamblea Oscura: se corrigen 32 transformaciones de los dos resultados (APROBADO / RECHAZADO), ajustando la unión y la línea de base de las piezas. No se redibujan píxeles ni se modifican paletas, UV, escalas, tiempos o alfa.
- ISO: 174 reequilibrios, 142 de líneas y 32 de páginas. Se conservan las palabras, la cantidad de filas y páginas, y comandos de diálogo fuera del segmento.
- DLC: 90 reequilibrios por variante, 69 de líneas y 21 de páginas. Los cinco binarios y las 18 asignaciones se reconstruyen desde A09M y se verifican por SHA-256. Se conservan música, voces, efectos y paquetes restantes.
- Cartelas: verificación binaria de los cuatro comandos A09W ya traducidos de las dos cartelas informadas, en todas las variantes. Hay otros candidatos de cadenas de script japonés, incluidas animaciones progresivas: no confundir esta auditoría con traducción total.
- Audio: el cambio musical en pantano es comportamiento original según el usuario y deja de considerarse defecto; no se modifica ningún recurso sonoro ni EBOOT en esta revisión.

Prueba estructural, no certificado de visualización o juego completo en PPSSPP. No se distribuyen ISO ni EDAT completos en GitHub. Los scripts requieren los archivos locales suministrados por el usuario. No sustituye la revisión lingüística del máster.
