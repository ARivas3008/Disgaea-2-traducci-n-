# V50–V52 — Cierre de cobertura textual del sistema y primera auditoría audiovisual

## Estado
Se continúa la revisión editorial del apartado 5, con aprobación anterior del usuario. No se modifican ES V3, JP, ISO, binarios ni checkpoint narrativo. Se revisaron los 2420 campos pendientes mediante lectura y clasificación por recursos, familias y excepciones; los criterios agrupados no certifican toda etimología individual.

| Lote | Campos | Propuestas |
|---|---:|---:|
| V50 mapas, Inocentes, THIEF, piratas, salas, senadores, delitos, peticiones y Sol Oscuro | 964 | 42 |
| V51 mensajes generales y enciclopedia | 1456 | 18 |
| Total nuevo | 2420 | 60 |

Mapas: 218 campos base y 10 de variantes. V51: 1105 mensajes, 351 campos de 39 fichas de enciclopedia. La numeración incluye pruebas internas y fragmentos de una misma frase.

## Catálogos y auditoría de unión
- [V50](../system/V50_CULTURA_MAPAS_SISTEMAS.tsv)
- [V51](../system/V51_CULTURA_MENSAJES_ENCICLOPEDIA.tsv)
- [Objetos V42](../system/CATALOGO_CULTURAL_OBJETOS_COMPLETO_V42.tsv)
- [Habilidades V46](../system/CATALOGO_CULTURAL_HABILIDADES_COMPLETO_V46.tsv)
- [Personajes V48](../system/CATALOGO_CULTURAL_PERSONAJES_COMPLETO_V48.tsv)
- [Música V49](../system/CATALOGO_CULTURAL_MUSICA_COMPLETO_V49.tsv)

QA de unión de los seis catálogos relecturados desde main contra JP V3 (blob 490e6acc1ca946bec4dc8a8361a022d405623542) y ES V3 A1/A2/B/C: 6108/6108 campos, 6108 claves únicas, cero ausentes, duplicados, divergencias de texto JP, offset o ES anterior, y cero divergencias de las secuencias conocidas de formatos %s/%d con anchura y símbolos πヾεηЭΞωжξ〃Д♪￥☆○×△□⑪④㍉∞. No certifica otros controles, longitud de bytes ni ejecución.
Total: 5731 conservados, 234 propuestas distintas, 43 campos expresamente con origen pendiente, 100 marcadores conservados. Las alusiones probables adicionales quedan anotadas. No confundir cobertura textual 100% con certeza cultural o avance total del proyecto. El mapa 6 truncado en la fuente japonesa requiere inspección de longitud. La variante 09:195 recupera Antiphona como título propio. Los nombres y clases mantienen convenciones provisionales hasta apartado 6.

## Nuevos hallazgos
- WISH 20:1: 芸術はプリニー爆発だ！！ parodia de la frase de Tarō Okamoto 芸術は爆発だ, popularizada por anuncio televisivo en 1981: https://artscape.jp/artword/5867/
- Senator 39:0: 銀河旋風 coincide con parte del título del anime 銀河旋風ブライガー, documentado en base japonesa de artes mediáticas; alusión probable, no confirmación de intención: https://mediaarts-db.artmuseums.go.jp/id/C7950
- Mapas 145–148 y 149–152: escenas numeradas, coreografía de lucha y protagonista dudoso, parodia de producción audiovisual del modo Axel; contexto de personaje televisivo descrito en https://game.watch.impress.co.jp/docs/news/079929.html
- Mapas 153–156 y 157–160: cocina, bocado vivo/danzante, 魔体盛り (deformación de 女体盛り) y espectáculo de despiece. Títulos también listados en https://11game.site/disgaea2-actare/
- InProgram 681: fórmula de soborno de jidaigeki, conexión con objeto de dulces dorados. InProgram 1030: rodaje de Makai Wars. InProgram 1031: 檻炎樽, juego gráfico de Oriental. En 389, 神螺 no es 神羅 de FFVII; semejanza fonética insuficiente.
- Consistencia de arnés/ギブス en WISH, Sol Oscuro y categorías; correcciones de nombres de Nijiranger y Prinniger, sin sustituir globalmente nombres ni aprobar anticipadamente.

## Evidencia audiovisual de la ISO entregada
Archivo dentro de ZIP: Makai Senki Disgaea 2 Portable (Japan) (PSP) (PSN).iso. Tamaño 854360064 bytes, SHA256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. Se leyó directorio ISO9660 (47 archivos), se extrajeron únicamente PMF para inspección, se ejecutó ffprobe y se decodificaron fotogramas mediante ffmpeg. Se muestrearon seis fotogramas por cada uno de los nueve PMF y fotogramas finales adicionales de MOV01–04, para identificar logotipos. Algunos seeks directos dieron cuadros corruptos, sustituidos por muestreo secuencial; no se afirma inspección exhaustiva de todos los cuadros.

[Inventario PMF V52](V52_INVENTARIO_AUDIOVISUAL_PMF.tsv), blob 6b0359adf5ef667a0bee95799334ab8f9340d1f5: 9/9 vídeos inventariados y con muestras visuales, duración total estimada 947,11 s, H.264. ICON1 144x80; MOV00–07 480x272. MOV02–07 identificados como anuncios de Infinite Loop, Prinny, Musō Tōrō, Hayarigami, Disgaea 3 y Hayarigami 2, respectivamente; MOV00–01 animaciones de la saga. No se confirma condición de activación ni identidad de todas las escenas. La promoción PSP pública fue documentada en 2009: https://www.4gamer.net/games/082/G008212/20090226018/ ; no se equipara automáticamente a MOV00.

Los paquetes restantes existen físicamente y requieren extracción/análisis:
| Recurso | Bytes | Cabecera |
|---|---:|---|
| ANMPACK.DAT | 68324111 | NISPACK, contador 337 |
| SHORTANIMEPACK.DAT | 6988559 | NISPACK, contador 156 |
| CUTINPACK.DAT | 441217 | NISPACK, contador 72 |
| MAPPACK.DAT | 45315469 | NISPACK, contador 287 |
| TXPPACK.DAT | 13589200 | NISPACK, contador 220 |
| NISGFX.DAT | 34896 | NISPACK, contador 4 |
| SOUND_01_JP.DAT | 199557121 | formato no analizado |
| SOUND_02_JP.DAT | 16385 | formato no analizado |
| START_JP.LZS | 5012594 | dat/LZS, pendiente |

Los contadores son valores LE32 en offset 0xC de la cabecera, no número certificado de animaciones únicas. No se escucharon pistas de audio, ffprobe solo identificó vídeo; quedan por analizar audio privado PMF, archivos SOUND, voces, letras, textos incrustados, sprites, cut-ins, movimientos y escenas. No se han ejecutado pruebas en PPSSPP. Las láminas de muestra se entregan fuera de GitHub; no se suben ISO, PMF ni recursos propietarios. El inventario de películas no equivale al cierre de referencias audiovisuales.

## Próximo checkpoint
Cerrar análisis audiovisual de animaciones y audio, con evidencia de activación, luego segunda lectura narrativa y auditoría integral de referencias pendientes. No cambiar porcentajes de otros apartados.
