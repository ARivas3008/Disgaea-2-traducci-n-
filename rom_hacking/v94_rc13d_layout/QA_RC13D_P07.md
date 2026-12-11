# RC13D-P07 — Márgenes de menús, prueba por recurso

Base P06 ISO 2a1376cfbdceebc5ffd49b1484ceaed917b7869e05364e7186f25f338d6b2dd0.
Bloqueo: el ZIP japonés disponible tiene 288784384 bytes frente a 404886462 bytes de datos comprimidos declarados en su cabecera local, sin directorio central ni EOF de deflate. Se recuperaron 737561927 bytes iniciales exclusivamente para reconstruir recursos verificables. No se rellenó ni ejecutó la ISO incompleta.
El respaldo P06 coincide con d3dc00610ee89b00ab8307e3b127a7fd5426c04b07eb3317e12687db03ed9692. EBOOT P06 reconstruido desde el delta RC11O y las capas exactas posteriores: 339c6f99f38c5d66c0b33b67f2645e530add594f2b6e7889aab064e63fcc17f1. START P06 reconstruido con el motor nativo de recursos y preimágenes: 93c0e95bb5abb57b0de26ddb4d77048c0e3f1f90b26a1441d5c8d28727232b3f.
Métricas extraídas de fontB.ftd (SHA 80107527760cd0b4bf06bc4922279f8111cf99648e0db23596e70ff62df77eda) y tabla RC12Y (6eac9909b0070dba0d34aa6bea908784cb20f7d15c7bbebd43679b2171fecde7).
| ID | P06 | P07 | Avance anterior/nuevo |
|---|---|---|---|
| 116 | Pronóstico solar | Sol Oscuro | 97/62 |
| 991 | Colección total | Colección | 92/58 |
| 159,474 | △Orden | △Ord. | 50/39 |
El ancho es avance calculado, no caja de tinta ni geometría certificada. Equivalencias editoriales propuestas para ganar margen, no modificación del maestro. La captura 12 permite estimar unos 92 px útiles en el menú; Pronóstico solar no aparece en ella y su riesgo se infiere por compartir la familia de opciones. Las capturas 02 y 14 motivan márgenes de colección y ordenación. No se declara que se haya corregido la posición de iconos ni el origen de dibujo.
TestCompact21 PASS: 1105 entradas, 4 cambios exactos, 1101 intactas, demás miembros START idénticos, rechazo de preimagen corrupta. Cinco variantes DLC reconstruidas a P06 y transformadas con sus hashes exactos, cubren 18 índices. START P07: aa040f1003d89ee29670e6f21f3d8f27b292205960d96f13f9083018cf6b966d, 4954660 bytes. DB P07: 249bff9419aea86f99d5201b625a5bd6821afb71965702159161a94564c99352.
No se cambia EBOOT, fuente, páginas de enciclopedia, diálogos, imágenes ni vídeos. El módulo se deja fuera de runPatch hasta verificar una instalación completa. No existe nuevo EXE P07. P06 sigue siendo última candidata acumulativa compilada. Siguen pendientes ventanas ampliadas, paliza persistente, NPC y enciclopedia reales. runtime_certified=false; release_allowed=false.
Delta y fuentes ZIP: 6774 B SHA 71cef065d30f6f70dace14c432c3a29eb81c3af13defe96d9b3624b4e19d8b75.
