# V34 — Apartado 5: ampliación del cotejo cultural

Base V33: a631ab4cf4ac222e75b2614fb41f0774e956c779. JP guion 432745937bc609b6cb23f56b2adc2e2eda58ac2f, catálogo sistema 490e6acc1ca946bec4dc8a8361a022d405623542; ES V34 f9892aa8667552ae8da95eaba789a7269412b131. 

## Resultados comprobados
- [Inventario](REFERENCIAS_CULTURALES_V34.tsv): 43 marcadores culturales, búsqueda literal en 1704 bloques, 190 pares marcador/bloque en 131 bloques únicos. 39 filas con criterio de conservación, 3 con criterio de corrección (dos bloques modificados; tres sustituciones), 141 para cotejo de variantes y 7 con origen pendiente. Las etiquetas registran criterios por marcador y no certifican una lectura individual de cada variante.
- [Cambios](CAMBIOS_V34.tsv): 3 sustituciones, en 2 bloques, evento 1451 DLC (eco probable de Karate Baka Ichidai; conservar apodo repetido) y 2003505 (metalenguaje de flags). 
- [Sistema](../system/V34_CULTURA.tsv): 30 campos con propuesta española, 8 señalados para cotejo especial. Armas, habilidades y perfiles. Incluye juego de palabras de G Gundam, sobornos de dramas de época, sumo, Asura, daimio, inversión escolar y alimentos. No son traducciones reintegradas.
- QA: {"blocks":1704,"es":1704,"unique":1704,"blockDiff":0,"refRows":190,"refDiff":0,"sysRows":30,"sysDiff":0,"changeRows":3,"lines":12529}. Se conservaron los códigos conocidos por bloque y campo, claves y número de líneas. Los 30 campos no se solapan con los 353 de V33; 383/6108 (6,27%) con propuesta explícita en TSV de sistema de V33–V34.

## Fuentes consultadas
- Kodansha: https://www.kodansha.co.jp/comic/products/0000003780 — título 空手バカ一代; el eco 格闘バカ一代 es inferencia textual, no confirmación autoral.
- Sunrise: https://www.sunrise-inc.co.jp/work/news.php?id=21444 — frase de G Gundam; en magic.dat 253:1 se sustituye 燃える por 萌える, doble sentido afectivo. Adaptación conserva calor y amor.
- Excite: https://www.excite.co.jp/news/article/00091159071784/ — eufemismo 山吹色のお菓子 de soborno en dramas históricos.
- NIS: https://disgaea.jp/4/download/dlc3.html — Nijiranger, héroe sentai; https://www.nisamerica.com/news/20090724.html — Raspberyl/Pram; https://nisamerica.com/nis-classics/vol-1/phantom-brave — Ash y Marona, habilidad de dragón de agua Eccarlate (grafía de localización inglesa posterior, no sustituir aún Écarlate); https://www.nisamerica.com/games/disgaea-2-pc — Dark Eclair, Gig y Miabel; https://document.4gamer.net/games/082/G008212/20090220039/ — Marjoly, Asagi, Nijiranger.

## Pendientes y medición
El 60% previo del apartado 5 era una estimación sin inventario definitivo; se amplió materialmente el trabajo, pero no es defendible declarar 100%. La búsqueda cubre todos los bloques recuperados por 43 marcadores, no todas las posibles alusiones. Falta lectura de variantes, ampliar búsqueda en objetos, habilidades, música, perfiles, textos restantes, alusiones sin marcador, gráficos, voces y escenas. Resolver o documentar incertidumbre (Wasabinikov, máscara de cristal, sardinas supremas, Royal King Dark III). Sin auditoría de activaciones, comparación de parche previo ni validación binaria. Para próximos lotes registrar decisión individual por clave y estado de evidencias, mantener métricas separadas. 
