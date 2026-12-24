# A09AG — regresión visual de espaciado de nombres personalizados
Fecha 2026-12-24. Reporte del usuario: «WAza» se dibuja con separación visible entre caracteres tanto en lista de despliegue y lista de personajes como en el HUD de estadísticas. Nombres predefinidos como Adell, Rozy y Pleinair no presentan el mismo síntoma.

## Comprobación reproducida
La comparación de EBOOT se realizó extrayendo los miembros virtuales de ambos xdelta acumulativos sobre ISO JP SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.
- A09AF patch SHA-256 c0ee878e6e432c5b9f4030f992be28d9abf096d2db03f91df77b1206a389c1bb; EBOOT a55025fa484c7acef51fff46ca3b26ff80d527af50ddd400453e3c442b2a6049.
- A09AG patch SHA-256 7749f0c07102ab52877152c367561e5a399d9ed7cd9c08d73eba4b5eab5cb282; EBOOT 8804e2bd92930bfa8c5e882512cc1a754093309ef004f50d0fb81acb280266bf.
- Reutilizado rom_hacking/qa/a09ac_cards_legacy_names_20261224/audit_legacy_names.py: 52 letras A-Z/a-z CP932 de ancho completo validadas en ambas rutas MIPS aisladas, tanto AF como AG.
- Los dos hooks (offsets 0x10e31c/0x18cc70) y la región de helpers [0x1bf240, 0x1bf48c) son idénticos entre ambas versiones (SHA-256 631532b25e48ed6dab6e02f572ac42de9a5f3037ca56ce8c09eb3997f493e0).
- El generador tools/reflow_ag.py solo reubica contenido de bancos de texto y refluye TALK; no reescribe estos helpers.

## Interpretación
La corrección A09Z/A09AC sigue presente en A09AG. No se confirma que la nueva versión haya revertido esos bytes. Las capturas sí confirman un caso real que la prueba aislada no cubre. No asumir que el nombre almacenado corresponde necesariamente a CP932 8260–8279/8281–829A; puede usar otra codificación o una ruta de renderizado distinta, o estar ejecutándose con estado guardado anterior. Un espacio real debe mantenerse. No corregir por modificación masiva de la fuente ni por cambio destructivo del nombre.
Pendiente: partida normal ULJS00183 que incluya WAza, fecha/versión de creación y prueba de carga normal sin savestate. Comparar un nombre nuevo con el mismo nombre antiguo en selección de despliegue, listado, HUD y edición. Si ocurre en partida normal, inspeccionar bytes y rutas de dibujo/medición, aplicar misma métrica proporcional a letras personalizadas sin alterar los datos guardados. Verificar también nombres con espacios reales, acentos, símbolos y nombres de NPC.
Estado: error visual abierto; prueba estática aprobada, ejecución no certificada; no se genera otro parche basado solo en esta prueba.
