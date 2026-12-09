# RC12P — contrato de integración y matriz QA de los rótulos

## Decisión
Se conserva el atlas RC12P, incluidas p de Papá, separación de Axel y rótulo Tiburón. No se cambia el guion maestro, no se reescala, no se incorpora una nueva fuente. El atlas y la tabla MIPS son una unidad inseparable. Papá aprobado; Axel corregido, no consta nueva aprobación visual explícita. No sustituir aún el acumulativo canónico.

## Preflight y orden de aplicación en el instalador autónomo
Se inspeccionó patcher/windows/engine.go (blob 47ed31c04faae8db48d1123f3d63f1af170ec710) y chapter_overlay.go (3bf1a529da83df31a2ea7ed67c8353d17f43f558). Actualmente runPatch aplica base, FontB y los 20 rangos históricos de capítulos antes de DLC; applyChapterISO exige exactamente 20 y verifica cada SHA de destino. Por eso no basta con superponer name.txp: una segunda llamada a applyChapterISO tras RC12P rechazaría el nuevo atlas. Se propone actualizar el flujo de staging de forma coordinada: validar primero la base y fuente, conservar el reemplazo único del prólogo aprobado, excluir SOLO el registro provisional name.txp de la aplicación de los gráficos, comprobar los 19 restantes y aplicar el nuevo atlas + la rutina MIPS. El inventario final sigue siendo 20 recursos gráficos. Mantener el manifiesto histórico fijado para recuperación; no alterar su hash a escondidas. Si se usa el helper Python existente, este trabaja como capa posterior al manifiesto completo y no se vuelve a ejecutar applyChapterISO.
 
Se generó y comprobó localmente el XOR directo original→RC12P sobre el miembro auténtico name.txp, no sobre la ISO íntegra. Origen SHA-256 ff90b02a0ee46615a3711318e09f59164c52c1b81faf1b9c6f0451b192d1344c, destino e6d75cafd2c788c439b30fe1c0b930d7760adc820720eac6336f885053f50026. Tamaño 32848 bytes sin relocalizar el miembro; 14523 bytes diferentes, XOR zlib 12212 bytes (SHA-256 20ef03655c77c1af69c2f2b8c12683f647906ddfb154f0a6659b5779b7084422). Roundtrip exacto PASS. Se añade build_direct_overlay.py para reproducirlo. Para el modo release exige la ISO original íntegra. El JSON generado localmente es un asset de desarrollo, no un parcheador compilado.
 
El ejecutable no se sustituye por un ELF original: modificar únicamente el bloque de 236 bytes VA 0x0888fe9c–0x0888ff88 del ELF acumulado tras comprobar sus cuatro contextos y preimagen; SHA del bloque RC12P 332bdb195042ce44579cc5d9e56e6637286774331af96d77ada2911dd72114eb. Localizar name.txp vía ISO9660/NISPACK y EBOOT por sus directorios, no asumir offsets después de reconstrucciones. Preflight de ambos cambios antes de escribir, escritura en staging privado, lectura posterior y verificación de todos los recursos. Si alguno falla no publicar salida. No tocar EDAT hasta comprobar el base y conservar la cadena RC11R/RC11T del DLC. Falta implementar este flujo coordinado en Go y probarlo con el acumulativo recuperado; no se ha modificado runPatch.

## Coordenadas y aceptación en juego
Anclajes nativos 88,176,304,392 px; y=178, baseline relativa 13. El ancho real no se reduce. La simulación previa cubre 88 combinaciones y cuatro IDs inválidos, pero no el clipping de GPU, el solapamiento real con retratos, caja, transiciones ni el uso de IDs por evento. Hay cinco IDs de ancho >128, correspondientes a cuatro textos distintos. En posiciones extremas Hombre enmascarado (181 px) se limita a x=0..180 o 299..479; con márgenes internos no sale de pantalla, pero puede invadir otro elemento. Si hay colisión, medir primero la zona libre real en el layout y desplazar el rótulo o reservar una franja libre conservando escala 1:1 y línea base; no reducir nombres ni alterar globalmente la interfaz por anticipado.

## Matriz por ID
Fuentes: revision.json y mapping/DISGAEA2_interlocutores_V12.tsv (etiquetas editoriales de guion, no prueba binaria), script/master/GAME_SCRIPT_MASTER.json. Los eventos indicados son candidatos de QA y no garantizan que la llamada gráfica use exactamente ese ID. Confirmar selector nativo y captura por separado, especialmente IDs duplicados.

| ID | Rótulo | Ancho × alto | Evento candidato | Prioridad |
|---|---|---|---|---|
| 1 | ???? | 71×19 | localizar selector | conservar máscara |
| 2 | Adell | 43×19 | 101 | inicial |
| 3 | Rozy | 46×20 | localizar selector JP | distinguir de ID4 |
| 4 | Rozalin | 61×19 | 101 | inicial |
| 5 | Hanako | 66×19 | 101 | inicial |
| 6 | Taro | 46×19 | 101 | inicial |
| 7 | Mamá | 51×19 | 101 | tilde |
| 8 | Papá | 46×21 | 101 | descendente aprobado |
| 9 | Axel | 39×19 | 109 | nuevo espaciado |
| 10 | Directora | 82×19 | 109 | contraste |
| 11 | Etna | 42×19 | 309 | normal |
| 12 | Laharl | 54×19 | 1110 | normal |
| 13 | Flonne | 58×19 | 1425 | normal |
| 14 | Escuadrón Prinny | 145×20 | localizar selector JP | largo, tilde |
| 15 | Tink | 40×19 | 206 | normal |
| 16 | Fubuki | 56×19 | 1009 | normal |
| 17 | Yukimaru | 78×19 | 602 | normal |
| 18 | Hombre enmascarado | 181×19 | 107 | máximo ancho |
| 19 | Mujer enmascarada | 163×20 | 107 | largo, descendente |
| 20 | Rey demonio Zenon | 163×20 | 107, 208, 802 | confirmar variante |
| 21 | Rey demonio Zenon | 163×20 | 107, 208, 802 | confirmar variante, comparte UV |
| 22 | Tiburón | 67×19 | 411, 1701 PSP | selector nombre 22 corroborado textualmente |

Secuencia de QA: evento 101 primero, 109 después, 107 para extremos, 411 para Tiburón, resto en sus eventos y variantes; localizar los selectores que faltan en los comandos nativos. Capturas a 480×272 y ampliación entera, comparar control JP en mismo diálogo y posición. Confirmar nombre visible completo, identidad, espaciado, línea base, margen, retrato y caja, cambio de interlocutor y transición. Repetir con paginación dinámica y DLC. No utilizar las 88 simulaciones como sustituto de 22 capturas reales. Revalidar prólogo, FIN, 17 carátulas y fuente RC11T como regresión.

## Bloqueos
El acumulativo completo no está disponible, falta recuperar manifest.json/base.d2p.gz y capas DLC; la ISO local recuperada sigue siendo un prefijo incompleto. Esta sesión no ejecutó RC12P ni el EXE Windows ni realizó ninguna reinserción acumulativa. No se afirma que la matriz de eventos esté certificada por selectores binarios, ni que el ajuste Axel haya sido aprobado visualmente. release_allowed=false.
