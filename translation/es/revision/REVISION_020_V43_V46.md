# V43–V46 — Cierre de cobertura cultural de habilidades

Entregable consolidado: [Catálogo cultural completo](../system/CATALOGO_CULTURAL_HABILIDADES_COMPLETO_V46.tsv), blob cf08a4873ed6993ceb01ce8655e42b670015bee9. Catálogo JP de referencia: 490e6acc1ca946bec4dc8a8361a022d405623542. ES provisional: A1, A2 y B de V3. Cada fila registra recurso, registro, campo, offset, texto JP, ES V3, propuesta, categoría, decisión, explicación y fuente cuando procede.

| Recurso | Campos revisados | Propuestas de cambio | Marcadores ？？？ |
|---|---:|---:|---:|
| base/magic.dat (372 registros) | 744/744 | 37 | 5 |
| 00/magic.dat | 52/52 | 0 | 46 |
| 05/magic.dat | 13/13 | 2 | 0 |
| 09/magic.dat | 12/12 | 0 | 0 |
| 13/magic.dat | 8/8 | 2 | 0 |
| 17/magic.dat | 6/6 | 1 | 0 |
| Total | 835/835 | 42 | 51 |

V43: 260 campos, 13 propuestas; V44: 250 campos, 15 propuestas; V45: 234 campos, 9 propuestas; V46: 91 campos, 5 propuestas. Cuatro campos ya tratados en V34 (188:1, 208:1, 253:1, 263:1) revisados de nuevo, no contabilizar como nuevos en total general. Se mantienen 736 campos sin cambio, 6 campos con etiqueta de origen pendiente, 51 marcadores conservados. Otras hipótesis se anotan como probables o posibles en la categoría y la justificación. Los registros de prueba y descripciones provisionales no se sustituyen por variantes sin evidencia de activación.

## Hallazgos
- 残像拳 (3): coincidencia léxica y conceptual con Dragon Ball; fuente oficial https://dba.bn-ent.net/character/kuririn.html . La intención del desarrollador no se acredita.
- 竜巻破裏剣 (10), 土竜弾 (31), 桃源凶 (102), 惨禍常 / 母乱帝亜 / 漢凶保護 (201–203), 千蹴り脚部突 (206), 千本脳苦 (325), 禍鳥風月 (331): juegos fonéticos/gráficos identificados por análisis lingüístico del original. Las propuestas para Raspberyl son adaptaciones creativas, no traducción literal de cada kanji; requieren decisión editorial.
- 大奇跡 (176): cita de La Pucelle 2周目はじめました, título documentado por NIS: https://nippon1.jp/consumer/lapucelle_best/
- 女吸血鬼召喚 (247): frase de Kanpei Hazama, documentada por Yoshimoto: https://news.yoshimoto.co.jp/news2014/2014/04/entry41680.php
- らぶらぶ肉球波 (253): eco de G Gundam y sustitución 燃える por 萌える; fuente https://www.sunrise-inc.co.jp/work/news.php?id=21444
- Variantes 00:211 y 00:223: técnicas de Eclair y Pleinair documentadas en prensa contemporánea de DLC: https://game.watch.impress.co.jp/docs/news/169888.html ; P Burgundy y Phantom Brave https://www.inside-games.jp/article/2009/05/22/35380.html ; conejo/tiburón como posible alusión a Inaba, no confirmada.
- 09:361 y 09:366–368: cruces con Phantom Brave, agua/Confine; https://dengekionline.com/elem/000/000/513/513426/ y https://nippon1.jp/consumer/phantom_brave_portable/system/system06_01.html

## QA y límites
Se comprobó igualdad de JP, offsets y ES V3 por clave contra los catálogos fuente, 835 claves únicas, cero duplicados, cero ausentes, cero filas inválidas y cero divergencias en secuencias de los símbolos conocidos πヾεηЭΞωжξ〃Д♪. El TSV consolidado se releyó desde main. Esta es auditoría de campos recuperados, no certificación de todos los posibles códigos de control, de la etimología de cada nombre, de activación de DLC, de anchura de texto ni de funcionamiento en PPSSPP. No se integraron propuestas en binarios. Mantener Prinniger X de V3 provisional en vez de Pringer de V34 hasta armonización. El juego de nombres de Raspberyl y el nombre de Dengeki Heaven, entre otros, requieren aprobación y cotejo de espacio.

## Avance acumulado
Objetos: 1228/1228; habilidades: 835/835. V34–V46: 2067/6108 campos con tratamiento cultural explícito (33,84%, 2063 de objetos/habilidades + 4 campos de perfiles V34), no porcentaje global del apartado 5. Siguiente recurso: char.dat y charhelp.dat (nombres, clases y perfiles), luego música, mapas, sistema restante, recursos audiovisuales y segunda lectura narrativa. No modificar avance de apartados 6–10.
