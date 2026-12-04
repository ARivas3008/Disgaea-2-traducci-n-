# V57 — Asociación estática de habilidades con personajes

## QA ejecutado sobre ISO japonesa
Se vuelven a extraer char.dat y magic.dat de START_JP.LZS mediante el extractor V56. SHA256 char: ddaac2d49c254c26d699ebcacdd7f2305884bb63a38de7b55918e125f5066bf9; magic: ef16b5eaae6b4a9b73da2f24d349aacdf7b2b091dfc6623076a05beda342c96c. 500 registros char, 372 registros magic, 2066 slots no vacíos, 2066 claves únicas (registro, slot). Los 2066 IDs y niveles coinciden con V56. 389 registros con slots y 111 sin slots. 315 IDs originales distintos.

2042 referencias directas a magic.dat (98,84%); 24 referencias a tres IDs especiales ausentes de magic.dat, ahora clasificadas como familias elementales condicionales documentadas. Cero slots sin clasificar. **100% de cobertura del catálogo estático de slots base, no 100% de resolución individual demostrada por ejecución.**

## Familias especiales
| ID original | Nivel | Fuego | Viento | Hielo/agua |
|---|---:|---:|---:|---:|
| 5001 | 1 | 701 ファイア | 711 ウインド | 721 クール |
| 5002 | 10 | 702 メガファイア | 712 メガウインド | 722 メガクール |
| 5003 | 25 | 703 ギガファイア | 713 ギガウインド | 723 ギガクール |

Los nueve IDs concretos se verifican directamente en magic.dat. La guía japonesa https://xn--1-td6bm19b.com/disgaea2-tengoku/special.html describe que la clase aprende la familia de resistencia elemental 50%; https://disgaea.fandom.com/wiki/Magic_Knight_(Disgaea_2) describe la mayor resistencia natural y niveles 1/10/25. La correspondencia de los tres IDs especiales se infiere de estos datos y patrón binario. No se ha trazado el algoritmo de selección, ni empates, ni elección exacta de elemento. No se sustituyen IDs especiales.

Registros afectados 153–158, 285 y 324. Familia 1180 a 0x4E y valor 1180 a 0x54 en todos. Los doce slots son idénticos: 921–929 (Weapon, Charge, Anti) y 5001–5003. Niveles respectivos 1,1,1,15,15,15,30,30,30,1,10,25. Los registros 285 y 324 (secretarias de Asamblea) coinciden con registro 153 desde byte 46 salvo 0x2E y sus IDs propios 0x4C–0x4D. No se afirma jugabilidad ni activación de NPC.

## Entrega
ZIP local Disgaea2_V57_habilidades_personajes.zip, con V57_PERSONAJE_HABILIDAD.tsv (2066), V57_ALIAS_ELEMENTALES.tsv (24), V57_QA.json, README_V57.md, habilidades_v57.py y anm_v56.py. Se ejecutó el extractor desde ISO y se releyeron ambos TSV; integridad ZIP comprobada. No se incluye ISO ni datos binarios originales. No se modifican juego, traducción o catálogos anteriores. El alcance no incluye variantes DLC, aprendizaje por armas o maestro, animaciones ni validación en PPSSPP.
