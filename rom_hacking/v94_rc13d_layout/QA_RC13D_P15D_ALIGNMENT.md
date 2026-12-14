# RC13D-P15D — Tiendas, Registros y Opciones (2026-12-14)

Aprobación explícita del usuario: modelo de Registros con columna de cifras a la derecha. Extender el centrado y ajuste de ancho P15C a todas las tiendas, y el criterio de columnas a Opciones. Aprobación de diseño, no certificación binaria.

## Inventario de consumidores por recuperar
Catálogo: translation/es/system/v90/SISTEMA_ES_V90_P06_C.tsv y patcher/rc12t/menus/labels.json (etiquetas efectivas históricas RC12T).
- IDs 869–875: siete variantes de Rosen Queen (torneo, puesto, Holt, Shura, Mundo de %s, dojo %s, casa de Axel). 873/874 requieren medir la cadena tras resolver %s, conservar parámetros.
- 896–897: hospitales; 929: tienda musical. Diez IDs iniciales de cabeceras, no diez pantallas verificadas. Aplicar a todas las tiendas de armas, armaduras, objetos y cualquier otro NPC comercial, incluidas variantes de DLC, una vez identificado su constructor. No restringir el despacho al ID871; tampoco aplicar a todos los cuadros globalmente.
- Registros 997–1012 y 1015: tiempo, daños, contadores, porcentajes, pisos y derrotados. Páginas 1/2: borde derecho común con reserva por máximo formato nativo, no por valor actual. Páginas 3/4: contador completo dentro del cuadro. Conservar navegación cuadrado, sonido, datos y unidades.
- Opciones: 119, 479–502. Cursor A/B, animaciones aliados/enemigos Sí/No, sistema Normal/Rápido, movimiento y texto Lenta/Rápida/Máxima según variantes reales, altavoz Mono/Estéreo, idioma de voces, BGM/voces/gritos/efectos. Confirmar mapeo, orden y número de alternativas en consumidor nativo. No cambiar opciones seleccionadas ni persistencia de configuración. Probar acceso desde título y partida.

## Implementación de desarrollo
review29_alignment.py reutiliza centered_header P15C con clasificación por consumidor verificado. Alinea tinta de etiquetas a un borde izquierdo, y valores a un borde derecho estable reservando advance y bearings de todas las alternativas. Las alternativas simultáneas tienen slots separados y anclajes fijos, sin cambiar y ni orden. Comprueba rectángulos de controles de audio nativos, sin moverlos. Si falta espacio, rechaza el modelo: se debe ampliar/redistribuir el panel nativo o revisar el caso, nunca recortar o reducir fuente automáticamente. No modifica texto, ISO, DLC, EBOOT ni configuración.

## QA
Ejecutado localmente: python -m unittest -v test_review29_alignment, 6/6 PASS, exit 0. Incluye 40 combinaciones de IDs/anchos de cabecera, casos de desbordamiento, alternativas de longitud variable, miles de combinaciones de bearings, control de audio y rechazo de solapamientos. Todos son fixtures sintéticos; los IDs iterados no equivalen a visitas reales a tiendas. SHA256 de fuentes locales: review29_alignment.py b781cf8d263f9be89d1ea7087eb82db61cac1efa124a978537a62921abae7b97; test_review29_alignment.py 33c5a9325c59e9d37d1a03f8f81ef178fc76be9d1b31a432c5f42f87c33d78d0. Sin nuevas capturas de Opciones ni ejecución PPSSPP.

## Bloqueo y aceptación
Falta recuperar P14 exacta y sus deltas, medir las cadenas reales de FontB, identificar cada consumidor MIPS, verificar los formatos máximos, y conectar posiciones de cursor/resaltado si dependen de geometría. Ejecutar todas las tiendas y variantes, cuatro páginas de Registros, cada opción y sus estados, comprobar guardado/reapertura y regresión de P14 antes de entregar EXE acumulativo. No se integra P15D al instalador ni a la rama de release. runtime_certified=false; patch_applied=false; release_allowed=false.
