# DLC visual 01 — ULJS00183
Fuente: ULUS10461.7z, carpeta ULJS00183. 18 EDAT (5 variantes por SHA-256) y PARAM.PBP. Los 7 EDAT estadounidenses se excluyen.
START: 21 miembros por variante; CUTIN: 72 por variante. Diferencias gráficas: anm0000.dat, face.dat, tres cut-in. 22 secciones distintas de animación, 40 planos, 107 combinaciones plano/paleta y cinco retratos distintos (20 variantes de paleta); sin palabras identificadas. Se conservan. 5920/5921 con paletas planas se inspeccionaron también mediante índices en gris.
El parche incorpora OMITIR (sys2.txp) a todos los EDAT, y traduce la etiqueta del ICON0 y TITLE de PARAM.PBP. Se mantiene logo oficial, dimensiones y tamaño de PBP, desplazamientos y trailer opaco de 32 bytes. No se ha determinado la función del trailer. No se certifica carga en PSP o PPSSPP.
Instalación sobre carpeta original japonesa extraída:
python aplicar_dlc_visual.py ruta/ULJS00183 ruta/nueva/ULJS00183
Reversión: mismo comando con carpeta parcheada como origen, nueva carpeta como salida y --reverse.
Verificados todos los 18 EDAT y PBP por hash y reversión; no beta. No incluye EDAT, PBP o ROM completos. Los textos de script y sistema DLC todavía deben integrarse con la traducción consolidada.
