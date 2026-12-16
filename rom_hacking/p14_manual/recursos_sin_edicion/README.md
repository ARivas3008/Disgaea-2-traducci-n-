# Recursos visuales sin nueva edición gráfica — respaldo PNG

Fecha 2026-12-15. Ocho PNG completos de la edición US, copiados byte por byte del ZIP Disgaea2_P14_Paletas_Nativas_Revisadas.zip, carpeta RECOMENDADAS/EN. [Manifiesto con dimensiones, SHA-256 y blobs](MANIFIESTO.json). Commit de archivos: 127fa99f4bd3d9032923f70d4deaa0db6c9e77d8. Los ocho blobs coinciden con los calculados en los archivos de origen y se verificaron en el árbol de la rama acumulativa. Sin edición ni IA generativa.

## Reutilización de rótulos oficiales US (5 atlas)
- Atlas 23, 38: Usagi/Pleinair.
- Atlas 394, 510: Axel/Pleinair.
- Atlas 476: Pleinair.
- Los cinco PNG completos se preservan como fuente visual; CLUT tabla 1, banco 0, según auditoría. Atlas 394 y 510 tienen un PNG US idéntico pero se conservan ambos nombres. Los atlas 476/510 tienen ancho JP distinto del US; no sustituir los planos completos. La capa existente transfiere solo los rectángulos de rótulos y tiene 18 ocurrencias con reinserción aislada documentada. [Capa y QA](../../v94_rc13d_layout/tv_presenters_native/README.md).
- Estado BINARIO_AISLADO_OK, no integrado en acumulativo.

## Conservar (3 atlas)
- 325 y 326: nombres propios en créditos.
- 739: indicador NO, misma grafía; función técnica aún pendiente.
- Se volvieron a decodificar los tres pares JP/EN del ZIP revisado y se confirmó igualdad RGBA exacta de cada pareja. Estos PNG EN son referencias; no hace falta sustituir los originales JP iguales.

## Otros siete candidatos de conservación
Atlas 25, 146, 519; bg311.txp, bg811.txp, tcg0007.txp, wbg11.txp. No forman parte de las 80 fichas del ZIP; su conservación es una propuesta histórica, no una nueva comprobación. El ZIP US original disponible en esta sesión no supera la apertura como ZIP completo (BadZipFile), por lo que no se acredita una extracción nueva de esos siete. No publicar supuestos PNG ni declarar verificación inexistente. Deben comprobarse con la fuente completa. 

No se modificó ninguna ISO ni se alteraron los estados o recuentos de integración. [Auditoría de clasificación](../../../audits/RC13D_CLASIFICACION_REUTILIZACION_GRAFICA.md).
