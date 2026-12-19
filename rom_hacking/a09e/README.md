# RC13D / P21 / A09E acumulativa experimental

Corrección de las regresiones informadas el 18/12/2026, tomando A09D como base exacta y conservando las correcciones anteriores. El xdelta final usa **la ISO japonesa original**, no la ISO A09D.

## Correcciones instaladas
- Siglas de estadísticas según la interfaz: PV, PH, PRE, VEL y ATQ. Sustituciones acotadas a registros de texto, evitando código ejecutable y coincidencias no relacionadas.
- 120 opciones abreviadas del tutorial expandidas a «Aprender técnicas especiales», 17 referencias ajustadas al nombre del menú Bonificaciones y 34 referencias adicionales a estadísticas en scripts codificados.
- Se reescribieron las tres líneas de la descripción de Adell para ajustarlas al ancho de su cuadro.
- Título del listado de premios: medida proporcional en lugar de la medida anterior que lo desplazaba fuera del cuadro.
- Panel Geo compacto: ampliación de 189 a 320 px, columna de efecto separada de la del color y límite de anchura del efecto de 213 px.
- DAÑO: reutilización del recorte de 100×27 px del PNG aprobado manualmente, sin reescalar el bitmap durante la edición del atlas; escala de dibujo igual a TOTAL y separación vertical de las dos filas.
- Corona de rareza: posición fija a la derecha del nombre, dentro de sus dos variantes de panel de información de objetos; ajuste proporcional de nombres largos con espacio reservado.
- Sombreado: alpha 116→180 en tres paletas de cabecera de state2.txp; negro opaco en la zona de MV donde había índice semitransparente. Resto de paletas y cadena de color conservados.

## Reconstrucción
Requiere Python 3, numpy y Pillow, ISO JP original, ISO A09D y su xdelta acumulativo exactos, y el PNG manual aprobado p004_sys5.png. Los hashes requeridos se comprueban en los scripts.

```sh
python edits_e.py A09D.iso p004_sys5.png
python build_e.py A09D.xdelta JP.iso A09D.iso A09E.xdelta A09E.iso
```

El manifiesto report_e.json registra offsets, modificaciones y hashes verificados. El reconstruido se comparó byte a byte contra A09D fuera de todos los intervalos modificados. Solo variaron EBOOT, SCRIPTPACK, START_JP y START_VM. No se incluye ISO, EDAT ni atlas comercial en el repositorio.

## Pruebas y limitaciones
- ISO objetivo: SHA-256 `1535d53ca0e92077210b4b7b9596c5d75b08d5f098697d66b0aef37b74143bc1`.
- Xdelta: 87 039 728 bytes; SHA-256 `5b5519758ee3eef2d4fa5e7ada1ed5297f25e5f3adeff1fad35a9b0f82de442d`.
- PPSSPP arrancó A09E y mostró la presentación traducida y la animación de introducción; aún no existe verificación visual exhaustiva de las escenas de combate, coronas, sombreado y menús corregidos.
- 1410 casos del ayudante MIPS de ajuste de nombres ejecutados en un intérprete de prueba con medición/dibujo simulados, no una prueba completa dentro de PPSSPP.
- 18 DLC A09D procesados localmente, cinco variantes distintas verificadas. Se conservan el contenido no afectado y los START_JP propios de cada variante; todavía no se comprobó carga de los DLC en juego.

Actualizador DLC: extraer el RAR A09D en un directorio, ejecutar `python patch_dlc.py carpeta_A09D carpeta_A09E` y utilizar los EDAT de la carpeta nueva. Los hashes de entrada/salida se encuentran en los manifiestos. No usar sobre DLC originales de otra versión.

Estado: **experimental**, correcciones implementadas y verificaciones estáticas superadas. Pendiente de validación visual específica y aceptación por el usuario antes de declarar versión final.
