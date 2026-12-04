# V36 — Cierre de la cola cultural V34

Base V35: db8606c6f82d9792a6c206b14f2fa953f4d156b8. JP inmutable 432745937bc609b6cb23f56b2adc2e2eda58ac2f; ES V36 864a239afcd362c7add47dd773ced943882a22ad (commit ac5477fd53b9c46acab767b4ded7bb40f47c610a).

## Alcance
Desde el evento 1102, talk11_jp.dat, registro 922, offset 0x29C2D, encabezado JP línea 10766, hasta el evento 2672001, talk00.dat, registro 900, offset 0x17032, líneas JP 34098–34110. Se cotejaron las 95 coincidencias pendientes de los 71 bloques restantes de la cola V34. Es un cotejo de pasajes seleccionados, no una nueva lectura continua de todas las líneas entre esos extremos.
- [COTEJO_CULTURAL_V36.tsv](COTEJO_CULTURAL_V36.tsv): 83 conservadas, 5 corregidas, 2 referencias confirmadas, 5 con origen no confirmado pero decisión de conservar. Total 95. Commit f5a1814f3334394945aebab09c37d3aca9175b42.
- [CAMBIOS_V36.tsv](CAMBIOS_V36.tsv): cinco sustituciones en cinco bloques. Se recuperan dos muletillas gozaru, se restituye la repetición de fanático de los combates, se ajusta un imperativo de Yukimaru y se unifica Escuadrón Maligno Akuranger. Commit e9f409c2ce8d768432c17d4149ca2dc74dd6e5e4.
- V35 + V36: 148/148 pares marcador/bloque de la cola con decisión registrada, 109/109 bloques. Las otras 42 filas V34 tienen criterio previo, no equivalen a nueva revisión individual.

## Investigación de referencias con origen pendiente
- Royal King Dark III (2 filas): personaje de Phantom Kingdom confirmado en material de presentación de NIS de 2005 y 2011, conservar nombre y título. https://game.watch.impress.co.jp/docs/20050214/phan.htm ; https://www.4gamer.net/games/136/G013645/20110826075/ . No certificar parentesco por estas fuentes.
- ガラスのお面 (2): conservar máscara de cristal. El manga de Suzue Miuchi se titula ガラスの仮面; similitud no demuestra alusión. https://www.hakusensha.co.jp/glass/
- 至高のイワシ (1): conservar sardinas supremas. Oishinbo utiliza 至高のメニュー y 究極のメニュー, pero no se verificó que esta frase lo cite directamente ni la identidad de Sakakibara. https://shogakukan-comic.jp/book?isbn=9784091925107
- ワサビニコフ (2): mantener Wasabinikov. Hipótesis de combinación wasabi/Kalashnikov sin fuente directa que la confirme.
- 家諦科/家庭科: homofonía escolar anotada; mantener Economía Doméstica en diálogo, evitando neologismo artificial. Revisar junto con la propuesta de sistema V34.

## QA
{"jpBlocks":1704,"esBlocks":1704,"unique":1704,"controlOrKeyDiff":0,"sections":154,"sectionEqual":true,"changedBodies":5,"esLines":12529,"queue":148,"logged":148,"uniqueLogged":148,"missing":0,"extra":0,"invalidLogs":0,"v36Rows":95,"changeRows":5}. Guion y registros releídos desde main tras publicar; cero diferencias de claves/códigos conocidos, correspondencia de secciones y referencias de línea conservadas. No se verificó ejecución, anchura ni semántica de todos los códigos.

## Avance y siguiente fase
Cola cultural V34: 100% con decisiones (148/148), 5 casos de origen sin confirmar. Apartado 5 global: estimación orientativa 85% (antes 80%), no porcentaje certificado. Restan revisión individual de criterios previos V34 cuando corresponda, búsqueda de referencias no detectadas, textos del sistema (6.108 campos recuperados) y recursos audiovisuales, así como cotejo con otras versiones y validación contextual. No se altera el avance estimado de otros apartados por este lote. No existe otro bloque pendiente de esta cola: no reanudar como si hubiera uno.
