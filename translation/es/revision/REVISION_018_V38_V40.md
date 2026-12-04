# Apartado 5 — V38 a V40: ampliación de la auditoría cultural

Base: V37. Catálogo JP 490e6acc1ca946bec4dc8a8361a022d405623542 y ES provisional V3 B d4b7d694cf4f1f4fde1e98663774ba8288ddbc56. No se modifican originales ni binarios.

| Lote | Registros | Pares nuevos | Campos cotejados | Cambios propuestos |
|---|---|---:|---:|---:|
| [V38](../system/V38_CULTURA_LANZAS_ARCOS_CUP_HACHAS.tsv) | 80–239 (excepto 96) | 159 | 318 | 20 |
| [V39](../system/V39_CULTURA_BASTONES_MONSTRUOS.tsv) | 240–319 (excepto 313) | 79 | 158 | 13 |
| [V40](../system/V40_CULTURA_TABLILLAS_ARMADURAS.tsv) | 320–399 (excepto 379) | 79 | 158 | 11 |
| Total nuevo | | 317 | 634 | 44 |

QA tras releer main: 782 claves nuevas acumuladas V37–V40, sin duplicados, sin solapamiento con V34, sin divergencias de texto japonés/offset, sin filas mal formadas. 800/800 campos de los registros 0–399 tienen decisión cultural explícita en V34/V37–V40; nueve registros ya constaban en V34. El archivo base/mitem.dat tiene 608 registros recuperados (1216 campos). La cobertura continua de los primeros 400 registros es 65,79%; dos registros adicionales de V34 (533 y 537) aportan cuatro campos fuera del rango. Total 804/1216 (66,12%) con tratamiento cultural explícito para base/mitem.dat. En todo el catálogo: 812/6108 (13,29%) de campos cubiertos por estos cinco lotes, no un porcentaje de referencias culturales. El 85% global de V36 sigue siendo una estimación sin denominador. No declarar 100% global.

## Hallazgos y criterios
- 173: Sledge Hammer!, nombre y fórmula de doblaje japonés, recuperación de nombre propio y remate. Fuente de apoyo: https://yutura.net/channel/70936/video/8fz8i29HrfY/ (reproducción del texto del canal oficial).
- 205 y 217: refranes del clavo que sobresale y del mundo lleno de ogros; posible eco del drama TBS https://www.tbs.co.jp/tbs-ch/item/d0100/.
- 210: Kintarō, hacha y delantal rojo, documentados por la Biblioteca Nacional de la Dieta https://ndlsearch.ndl.go.jp/books/R100000002-I029418296?ar=4e1f.
- 272: título de programa de adivinación documentado por BPO https://www.bpo.gr.jp/?p=1798.
- 276: posible eco de TRICK, no cita completa verificada https://www.yamada-ueda.com/.
- 298: Hanshin Tigers y Dōtonbori; fuente oficial https://hanshintigers.jp/data/uniform/uniform_2009.html. No asegurar que la recuperación en 2009 motivara el texto sin cotejo PS2.
- 326: frase de Rei, coincidencia con episodio 45 de Hokuto no Ken https://lineup.toei-anim.co.jp/ja/tv/hokuto/episode/45/.
- 333: posible eco de Ju-on, no intención probada; la adición explícita del título en la propuesta es opcional y requiere aprobación editorial.
- 396: transformación cronometrada recuerda Gavan, aunque el tiempo es distinto; https://www.kamen-rider-official.com/news_articles/53.
- 44 campos propuestos no equivalen a cambios integrados. Revisar nombres largos, anchura y consistencia antes de aplicar; todas las alusiones probables siguen diferenciadas de coincidencias verificadas. La familia 石版 puede requerir revisión terminológica transversal de lápida/tablilla en apartado 6.

## Siguiente checkpoint
Continuar desde base/mitem.dat 400:0 hasta 607:1, omitir claves ya tratadas de V34. Después revisar magic.dat, char.dat, charhelp.dat, music.dat, nombres de mapas, mensajes restantes, variantes DLC y referencias audiovisuales. Mantener una cola explícita de casos inciertos; resolver con fuentes o conservar con justificación. Para cerrar el apartado 5 se necesita además lectura contextual de alusiones narrativas no detectadas por marcadores y validar el texto final. No se han probado en PPSSPP, ni se modificaron los apartados 6–10.
