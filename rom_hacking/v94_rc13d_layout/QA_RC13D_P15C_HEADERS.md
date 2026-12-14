# RC13D-P15C — Cabeceras de una sola línea (2026-12-14)
Decisión del usuario: conservar una sola línea si cabe, centrar el texto y ceñir el rectángulo al contenido. Sustituye el esquema de dos líneas mostrado en P15B para cabeceras de tiendas; no cambia la política de diálogos.

## Evidencia visual revisada
- image(20261214-195003).webp, 1600×906: cabecera de Rosen Queen ocupa todo el ancho y se recorta por la izquierda. Fragmento visible «ueen, sucursal de la aldea de Holt» aproximadamente 665 px de captura, unos 200 px a escala horizontal de 480. Falta el prefijo; no se puede medir su anchura real desde esta captura.
- image(20261214-195042).webp, 1600×898: cabecera «Tienda de música», aproximadamente 795 px de rectángulo y 325 px de texto en captura (239 y 98 px nativos respectivamente). Hay margen horizontal excesivo. Menú de opciones, guía de botones y HL están separados verticalmente.
- La captura 201426 muestra un esquema de dos líneas, no una ejecución del motor. Se rechaza ese diseño para la cabecera de tiendas.

## Cambio
Se elimina la sustitución editorial del ID871 de review26.go: se conserva «Compañía Rosen Queen, sucursal de la aldea de Holt» sin abreviar, salvo futura revisión explícita si el ancho real no cabe. Quedan 13 sustituciones DB en P15. El modelo review28_headers.py calcula la posición centrada de tinta, y ancho simétrico mínimo que cubre el avance y los bearings, más 8 px de margen interior a cada lado, dentro del intervalo [8,472]. Conserva exactamente y, altura y posición vertical del texto del consumidor nativo. No modifica fuente, saltos, interacción ni el resto de paneles. Rechaza medidas que no quepan en una línea; no recorta, escala ni convierte automáticamente a dos filas. Un ancho de 300 px es solo un ejemplo de prueba, no medición del encabezado completo.

## QA
4/4 pruebas Python ejecutadas y aprobadas: 448 anchos, combinaciones de bearings de -3 a +3, rechazo de desbordamiento, texto conservado. Go TestReview26 y sus tres subpruebas de rechazo PASS en harness con stubs de E/S; no instalación completa. Las capturas justifican que se reduzca la caja sin cambiar la disposición vertical, pero no prueban la seguridad de un hook aún inexistente. Pendiente medir el título completo con el renderer de P14, identificar y verificar cada constructor compartido por NPC, integrar solamente en esos consumidores, y comprobar en PPSSPP. No aplicar globalmente a menús, diálogos ni avisos multilínea. No se ha generado ISO/EXE. P14 exacta continúa siendo requisito. runtime_certified=false; patch_applied=false; release_allowed=false.
