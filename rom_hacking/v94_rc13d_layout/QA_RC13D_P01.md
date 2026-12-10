# RC13D-P01 — Auditoría visual del 10-12-2026

Base exacta RC13C: fde23f09a9f30d5f2d997dacd1e8ab4d2126bc9f63924eecff8df71f92b31c65.
Se inspeccionaron las 16 fotografías del usuario por orden cronológico. No se declara resuelta la totalidad del lote.

| Captura (hora local) | Síntoma | Estado |
|---|---|---|
| 01 17:47:55 | Oficio de Solange recortado; letras omitidas en etiquetas de equipo | Causa de letras aislada; oficio pendiente |
| 02 17:49:42 | Rótulo de colección invade porcentaje | Pendiente de geometría |
| 03 17:50:30 | Etiquetas, iconos y separación del registro de colección; interrogaciones de entradas desconocidas no son por sí mismas un fallo | Revisar |
| 04 17:51:02 | Cabecera de registros sale de su caja; control Cambiar/página | Pendiente de geometría |
| 05 17:51:58 | Descripción de Mago calavera invade panel contiguo | Pendiente de redistribución de las ocho filas |
| 06 17:52:57 | Frase de guía termina a mitad de oración; comprobar siguiente página | Continuación localizada en banco, ejecución pendiente |
| 07 17:53:34 | Cursor se superpone al inicio de opción de hospital; no hay desbordamiento textual inequívoco | Revisar contra original |
| 08 17:54:28 | Nombre del área sobresale por la derecha | Pendiente de geometría |
| 09 17:55:12 | Texto residual «paliza!» y símbolo bajo caja; diálogo Adell | Pendiente de limpieza de estado |
| 10 17:55:38 | Mismo texto residual durante diálogo distinto de Rozalin | Pendiente de limpieza de estado |
| 11 17:56:29 | Mismo texto residual con cuadro de exclamación | Pendiente de limpieza de estado |
| 12 17:59:09 | Opciones de combate sobresalen por la derecha | Pendiente de geometría |
| 13 18:03:15 | Alturas/potencia invaden números; pérdida de n después de paréntesis | Puntuación probada en otro contexto; columnas pendientes |
| 14 18:03:54 | (inguno), icono sobre Ordenar y separación de listas | Puntuación probada en otro contexto; composición pendiente |
| 15 18:05:53 | Rótulo ataques consecutivos invade contador; (rmas)/(tros) | Puntuación corregida en prueba aislada; composición pendiente |
| 16 18:07:10 | Cabeceras de bonificación/recompensa invaden barra y panel contiguo | Pendiente de geometría |

## P01: corrección MIPS confirmada
En el renderizador FontB, 0x088a9c6c ejecuta slti v0,s2,46 antes de la ruta de ASCII imprimible. La puntuación menor que 46 toma el salto que evita retroceder el puntero tras la lectura anticipada del segundo byte. Se sustituye el umbral por 33, manteniendo la ruta de controles 0..32 y los tratamientos explícitos de punto y guion. Preimagen 2e00422a, salida 2100422a. Offset ELF 0xa5cc0; offset ISO 859731136.
Se hicieron dos copias diagnósticas con las mismas etiquetas temporales en título: (Armas), (Otros). Control PPSSPP 1.20.4 muestra (rmas), (tros); corrección muestra (Armas), (Otros). Cero coincidencias Bad memory access, Bad execution, outside ISO y Stopping emulation en los dos logs durante esa prueba. No se probaron todos los signos ni las ventanas de combate. Audio dummy.
Se creó además copia de RC13C sin etiquetas diagnósticas, cambiando exactamente un byte. SHA ISO 5ddaf32e2ff81472e62c27cab2c6af9da1a8b89c1673871a8e27dc34a89590cc; SHA EBOOT df2189bd62b4e2435e0e2ec2ac0d5fe72dbb3e8daaca95b677ed7fd4025ff96e. Comparación completa de ISO confirma único cambio. El módulo punctuation16.go permite encadenar la corrección al instalador; todavía no se ha invocado desde runPatch ni compilado/probado un instalador RC13D nuevo.

## Otras causas comprobadas
- char.dat contiene Solange y «Vendedora de armaduras» completos (22 bytes más NUL). No acortar el maestro: el truncamiento sucede en el consumidor/copia o en el dibujo.
- El banco narrativo efectivo se localiza leyendo la base y el contador MIPS: 0x241800, 10529 filas de 128 bytes. talk01_jp.dat evento 104 registro 928: filas 4186–4188 de Adell, separador de página 02, fila 4189; filas 4190–4192 de Rozalin y 4198–4200 de exclamación. La cadena residual no figura en esas páginas. Evento 2002056, registro 187, tutorial hospital, contiene la expresión paliza y marcador final. Hipótesis de estado residual/fila excedente: no se ha demostrado todavía la función concreta que no limpia las filas.
- Evento 2002751 registro 274 (guía del registro) filas 3283–3285, separador 02, 3286–3288: la continuación existe en binario; probar paso de página antes de afirmar pérdida.
- InProgramTxtDB.dat IDs 114,115,117,147,148,172,380,689,767,768,770,780,991,996: anclas exactas para regresión. No se deben aplicar límites de caracteres globales.
- Mantener RC12Y, glifos, tamaño y kerning. Medir por ventana el espacio de texto descontando iconos, números, barras y columnas; ajustar geometría o etiqueta equivalente sin pérdida de contenido; reflujo de descripciones y paginación por perfil. Verificar estado de filas al abrir, pasar página y cerrar. No modificar imágenes ni vídeos en esta fase.
- Las capturas son evidencia de fallos, no certificación de una versión completa. La numeración corresponde al orden cronológico del ZIP del usuario. RC13C sigue siendo la última candidata acumulativa entregada; RC13D-P01 es una corrección de desarrollo aislada. release_allowed=false.
