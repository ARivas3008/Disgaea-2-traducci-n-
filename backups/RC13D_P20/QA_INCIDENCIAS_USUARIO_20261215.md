# P20 FULL — incidencias de betatesting del usuario (15-12-2026)

Estado: P20 no aprobada. Evidencias aportadas por el usuario en PPSSPP Android, ISO parcheada mediante XDELTA. No se ha cotejado el SHA de la ISO del teléfono. Este registro no implica una corrección implementada.

## INC-001 — Crítica, reportada
Desaparición de los carteles de combate: inicio de fase, cambios de turno, Game Over y Stage Clear. Investigar ANM 9001 de P19/P20 frente a original y P18A. Causa no demostrada. Criterio: aparición, animación, legibilidad, desaparición correctas en los cinco eventos reales de combate; preservar el resto de avances.

## INC-002 — Alta, confirmada visualmente
Registros páginas 3/4 y 4/4: el contador de enemigos derrotados rebasa el borde derecho del cuadro aun con numerador cero. Capturas 1000034396.jpg y 1000034397.jpg, 1536×691. Revisar coordenadas de texto y contador, anclaje y margen interior; no alterar datos. Criterio: contador completo dentro del cuadro en ambas páginas, con 0 y máximo posible; evitar solapamiento con etiqueta y listado.

## INC-003 — Riesgo de maquetación, pendiente de reproducción con valores grandes
Registros páginas 1/4 y 2/4: valores numéricos muy próximos al borde derecho. Capturas 1000034391.jpg y 1000034395.jpg, 1536×691. Comprobar alineación y dirección de crecimiento, ancho de cada campo y valores máximos reales: tiempo, vueltas, daño, bajas, nivel, reencarnaciones, porcentajes y Mundo de los Objetos. Usar partidas avanzadas sin modificar originales; si es necesario usar copia de prueba con valores límite válidos. Criterio: márgenes internos consistentes, números completos sin invadir etiquetas ni recuadros, conservar datos y formato numérico.

## INC-004 — Baja, propuesta editorial del usuario
Menú del NPC del periódico de Veldime (captura 1000034398.jpg): cambiar «Escuchar la explicación» por «Escuchar el tutorial» si el contenido y japonés original respaldan esa función. Revisar opciones equivalentes de otros NPC para mantener coherencia sin sustituir indiscriminadamente explicaciones que no sean tutoriales. Criterio: texto natural, fiel al original, visible íntegramente y opción funcional. Pendiente de integración y prueba.

## INC-005 — Alta, confirmada visualmente
Sala de música, captura 1000034404.jpg: el título largo «Susurros del mundo demoníaco (versión de caja musical)» desborda el cuadro inferior y también el campo de título a la derecha. Revisar además el margen del comando Detener. Adaptar ancho/anclaje de cuadros o presentación nativa sin perder títulos completos.

## INC-006 — Media, confirmada visualmente
Tienda, captura 1000034406.jpg: ampliar cuadro lateral Probar / Comprar / Cancelar y sus márgenes, manteniendo iconos, funciones y posición dentro de pantalla.

## INC-007 — Alta, confirmada visualmente
Tienda, captura 1000034406.jpg: la descripción inferior del objeto rebasa el cuadro. Adaptar presentación nativa para mantener descripción completa dentro del área. El usuario excluye expresamente de corrección los nombres largos de armas que se superponen a HL: conservar los nombres completos y aceptar esa superposición, sin acortarlos ni modificar esa lista por este motivo.

## INC-008 — Alta, posible corrupción dinámica
Captura 1000034407.jpg, hospital: título de Rozy se muestra truncado («Hija del rey demoni…») seguido de carácter japonés residual. El usuario reporta que en combate el título se corrompe y aparecen números. El segundo síntoma no está documentado visualmente todavía. Auditar títulos de personajes y clases, especialmente límites de campos, codificación, terminación, relleno, referencias y lectura en las distintas interfaces; comparar original, P17/P17A/P17B y P20. No atribuir causa definitiva sin prueba. Criterio: títulos completos y estables, sin residuos ni números espurios, en hospital, estado y combate, también al cambiar de personaje o clase. No modificar estadísticas ni nombres de armas.


### INC-008 — Evidencia adicional de combate
Captura 1000034409.jpg: el panel de Rozy en batalla muestra el título truncado, carácter japonés residual y caracteres alfanuméricos espurios posteriores (se distinguen C y BD). El síntoma dinámico queda confirmado visualmente. El usuario observa que Adell no presenta el problema pese a tener un título más largo; tomarlo como control positivo, sin asumir que ambos campos tengan capacidad o implementación idénticas. Priorizar comparación de registros, terminadores, relleno, codificación, punteros y lecturas contiguas; no limitar la reparación a acortar títulos o ampliar cuadros. Causa raíz aún no demostrada. Captura referenciada, no transferida al repositorio.

## INC-009 — Alta, superposición en indicador de lanzamiento
Evidencia de combate/tutorial de lanzamiento aportada en la tanda de capturas 1000034408.jpg, 1000034410.jpg, 1000034411.jpg. Las etiquetas Distancia y Altura se solapan con sus valores/unidades en el cuadro superior derecho. Revisar coordenadas, anclajes, ancho de etiquetas y campos numéricos. Criterio: dos filas legibles, sin solapamiento con números o unidades en todos los valores válidos.

## INC-010 — Alta, desbordamiento del indicador de lanzamiento
En la misma tanda se observa el valor de distancia parcialmente fuera del cuadro por la izquierda. Ampliar o adaptar el cuadro y recolocar sus elementos internos sin invadir pantalla ni modificar la lógica de lanzamiento, alturas, distancias o unidades. Criterio: todos los elementos dentro del cuadro con margen suficiente, incluido el máximo valor válido. INC-009 e INC-010 pueden compartir causa y reparación, aún no demostradas.

## INC-011 — Baja, traducción/composición de paneles Geo
Capturas de la misma tanda muestran AzulPanel y RojoPanel. Corrección solicitada: Panel Azul y Panel Rojo. Auditar todos los colores y variantes; determinar si se trata de cadenas independientes o concatenación dinámica color+Panel. Corregir orden y separación al español, mantener colores, efectos y mecánicas originales. No modificar los porcentajes de los efectos Geo por esta incidencia.

## Observaciones
Los ???? de enemigos desconocidos no se clasifican como defecto sin evidencia adicional. Los nombres de las capturas son referencias a archivos entregados en la conversación; no se han subido los JPEG al repositorio. No se ha modificado la ISO en esta tanda de registro.
