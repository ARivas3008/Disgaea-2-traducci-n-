# RC12Q-B — título y opciones, primera fase
Base RC12P auténtica: 862767104 bytes, SHA-256 6b2d7f548e167065ec56587ed8beca5ecf3754f9396900008893a052e31d7160. Sin modificar el maestro ni la rama canónica. Prioridad pedida: menús antes del betatesting de campaña.

## Resultado binario
InProgramTxtDB.dat estaba idéntico al japonés. Se recuperó el plan V93-S01, con compresor nativo V93-S02, y se cambiaron 30/1105 IDs: 119, 479–502, 916–918, 921–922. Los otros 1075 quedan byte a byte idénticos como cadenas; los demás 20 miembros START se conservan intactos. Se verificó la reconstrucción, roundtrip LZS, directorio ISO y comparación íntegra fuera de los rangos permitidos. START permanece en su asignación original (4964981 de 5012594 bytes disponibles); EBOOT, SCRIPTPACK, fuente, gráficos y audio no cambiaron. DLC no modificados: pueden contener todavía la tabla japonesa y requieren una integración por variante.
- RC12Q-A (rechazada por recortes): c133c62d7b30cbc5786b895f81758873eb314959661fdfe4d2a0109effae171a.
- RC12Q-B: 4f6693e6c90e1349ae7bd4dc7911829ea03d5bc4d71d31df404378313da5058b.
- START B: bf45076f11f03ec995680e93ffd4271130883ee1ecee5392e81c3e99fc165f87.
- DB B: 15e6b0185e873e0af524811f69c95b079be5681dd0baa9286890d50f8e604ae1.

## QA PPSSPP 1.20.4
Xvfb 960×544, OpenGL software, audio SDL dummy; sin cheats ni reemplazo externo de texturas, IgnoreBadMemAccess=False. A mostró «Nueva partida» fuera del cuadro y solapamientos de etiquetas con valores y barras. B corrige estos defectos en las capturas observadas manteniendo tamaño de fuente. Se eligieron abreviaciones de presentación provisionales, no una modificación editorial aprobada.
- Título: Empezar, Continuar, Opciones, sin recorte visible.
- Configuración: Cursor, Anim. aliados, Anim. enemigos, Sistema, Movim., Texto, BGM, Voces, Gritos, Efectos.
- A/B, Sí/No, Normal/Rápido, Normal/Rápida/Máxima, modificación de las cuatro barras: cambios observados; no se probaron exhaustivamente todos los estados ni persistencia.
- Regreso al título, Continuar (pantalla nativa vacía), Empezar (transición al paisaje del prólogo). No se verificó la campaña ni el texto del prólogo de B en esta sesión.
- Cero coincidencias en el log de Bad memory access, Bad execution, outside ISO, Stopping emulation, ATRAC_NO_DATA y UNKNOWN_FORMAT. No certifica audio audible ni ausencia global de errores.
- Espaciado amplio entre Anim. y aliados/enemigos aún mejorable; las etiquetas compactas requieren aprobación. Altavoz, idiomas y otros IDs incorporados no se observaron en la pantalla japonesa.

## Evidencias (SHA-256)
A título d980df589f3eb39c929f18ed7d6041685a70d67b06101b969bfd1a8009874f8d; A opciones fd026119b02e0c651b81f8cff7b8cc2cfc4f552b0d7dbc092e6683d59976bbe4.
B título d552a87e995b8dd7c4f6cfb4e2bd5c9e05b43e06a6e9dabaf55ab881f1072765; B opciones 97d584969b1a392313b7e9f6a32f455fdfef41ed479924dbdd76eb51e3f4ff27; B estados 3cfbf53929e016a0db034d58d78982e65a79832273f7261986901a5fe5a4804e y 10fdb96d06c59bb310a1cea82484cafba16408c71359d3e2794d64b1e3f3053a; B barras f8ef01cb4f4e8c2463a4bdca78926601fdde539eab67032e27131e310b391dc5; carga c7eb81bfd1363dfe0f4700e71e2c88296a17e278ff621de6c1d11a2a7a04dca6; nueva partida 76927f436d26540798001a51643a7cda29ada1f5b564ff4efd8bcef47319d971.
ZIP local RC12Q_B_menus_evidencias.zip: 5113574 bytes, SHA-256 8cdf1da727c78b0cea928e1aa4fa1fd1a674b80205975fdc8e038899b434239f; capturas, QA_B.json, log y fuente. No se publican ISO ni DLC comerciales.

## Reproducción
Desde el clon: python rom_hacking/v94_rc12q_menus/apply_title_options.py RC12P.iso RC12Q_B.iso QA_B.json (Python, numpy, g++). Este script es una herramienta de desarrollo, no un instalador de usuario.
Próximos menús: pausa y estado, equipo e inventario, batalla, tiendas/hospital/almacén, Asamblea Oscura, Mundo de los Objetos, selección de mapas, habilidades, creación y reincarnación, confirmaciones, variantes DLC, cuadros y textos gráficos. Mantener identificación de cada cadena, controles y pruebas reales de cada interfaz. No se declara 100% de menús ni se fusiona a la rama aprobada. release_allowed=false.
