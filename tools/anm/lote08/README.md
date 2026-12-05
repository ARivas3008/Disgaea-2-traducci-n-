# ANM08 — Recuperación y auditoría masiva

Base ANM07: `7ac4314035c96c1acfd915d6cfd7e91e269d1bcd`. No sustituye ningún parche anterior.

- Cinco TSV históricos regenerados desde la ISO japonesa ULJS00183 v1.02 y verificados contra el manifiesto V91-P02. El recuperador se ejecutó dos veces en un árbol de prueba, sin sobrescribir datos distintos.
- 287 mapas, 1003 componentes incluyendo recursos directos; 605/606 texturas DATPSP completas y dos prefijos TX2 válidos. 607 reconstrucciones binarias exactas; 252 atlas únicos, 249 RGBA distintos; 252 cribados inicialmente, 22 en detalle. 41 candidatos de inscripción/ornamento requieren contexto.
- mp09601.lzs contiene una segunda textura DATPSP incompleta: declara 66576 bytes y dispone de 64448. No se encontró prefijo idéntico entre las texturas completas. MP03265.TX2 vacío; MP50102.TX2 contiene 1024 bytes adicionales opacos. 28 texturas estrechas conservan una hipótesis de disposición lineal.
- 9 PMF decodificados, 28482 fotogramas, avisos DTS en MOV01 y MOV06; no se detectó audio mediante ffprobe. No se certifica traducción de subtítulos ni sincronía.
- Paquete local entregado en chat: Disgaea2_ANM08_Recuperacion_Mapas_PMF.zip, 346175 bytes, SHA256 64e381da594dc8d1d93dd449e3d191fd4eb42cf8e5d663afec706a1681a499c9, 22 archivos, íntegro. Contiene cinco TSV exactos, catálogos nuevos y herramientas de auditoría, no recursos originales ni ROM. Sus bytes no se han transferido a GitHub. Los cinco TSV pueden regenerarse desde un clon y la ISO original con el recuperador publicado.

Desde la raíz del repositorio, en un entorno local con la ISO original:

```sh
PYTHONPATH=tools python tools/anm/lote08/recuperar_historicos.py original.iso .
git add audits/recuperacion/{ISO_FILES,MAPAS,MAPAS_COMPONENTES,NISPACK,TXP_QA}.tsv
```

No usar Python -O. Los cinco hashes Git están fijados en el recuperador. La publicación de los cinco TSV debe verificarse posteriormente contra esos hashes. No se alteró la ISO ni se publicaron nuevos parches; gráficos ANM07, Visual05, créditos, reinserción narrativa/sistema y pruebas del motor siguen abiertos. No equivale a traducción global al 100 %.
