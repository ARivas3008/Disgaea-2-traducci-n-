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

## Confirmación del usuario y diferencial AF → AG (segunda auditoría)
El usuario confirmó explícitamente que WAza se veía correctamente en A09AF, la versión inmediatamente anterior a A09AG. Indicó además que el resultado cambia según la carga de partida; falta confirmar si se trata de guardado normal anterior/actual o estado rápido.

- Comparación de los 47 miembros ISO: solo EBOOT.BIN, START_JP.LZS y SCRIPTPACK.DAT difieren.
- Los 255938 bytes diferentes de EBOOT están exclusivamente en los bancos [0x241800, 0x38a880) y [0x392800, 0x4df000); 0 diferencias fuera de los bancos. No hay cambios en instrucciones, métricas y helper de nombres entre AF y AG.
- En START_JP.LZS solo difiere talk00.dat (220144 bytes en ambas); dentro de SCRIPTPACK.DAT difieren únicamente 17 TALK. Los miembros fontB.fnt y fontB.ftd son iguales. El fichero externo NAME.DAT es idéntico.
- Se localizó un estado antiguo ULJS00183_1.02_0.ppst aportado previamente, se descomprimió y se verificaron los registros de personajes: incluye Watkins, Harvey y Berry Melon, pero todavía no el personaje WAza. Tampoco contiene las secuencias de los dos hooks A09Z de AG. Por tanto, ese estado antiguo no permite reproducir el caso actual y no se debe confundir con una partida normal actual.
- Próximo paso: recibir la carpeta SAVEDATA de la partida normal que reproduce WAza separado, así como, si existe, el guardado correspondiente que lo muestra compacto. Comparar codificación del campo del nombre y comportamiento al cargar, sin modificar la partida original. Si se confirma una regresión de bancos, preservar sus referencias y comprobar la rutina real de dibujo antes de generar una versión acumulativa.
