# V33 — Primer catálogo de nomenclatura de sistema

Base: ES V32 blob 6970c765dbef67100edb375ee530aa8610a7c6f6, JP diálogo 432745937bc609b6cb23f56b2adc2e2eda58ac2f, catálogo JP 490e6acc1ca946bec4dc8a8361a022d405623542.

## Entregables
- [V33_DUNGEON.tsv](../system/V33_DUNGEON.tsv): 228 registros (218 base, 10 DLC). 129 alineados con encabezados del guion por coincidencia literal de nombre JP; 98 propuestas editoriales; 1 propuesta con fuente truncada (base/dungeon.dat 6:0). Blob 6db67d9fc9ec7b0f80fe38173843bc06cd77daa4.
- [V33_HABIT.tsv](../system/V33_HABIT.tsv): 125 registros (49 especialistas/otras funciones y 76 entradas 大好き屋). 84 propuestas editoriales y 41 marcadas explícitamente para cotejo contextual. Blob 6a133f0d9908a0f1332824cafbdfff3622ceb375.
- Ambos archivos conservan clave de variante/archivo/registro/campo/offset y texto JP exacto del catálogo. Se conservaron nombres repetidos por registro. Se releyeron después de publicación: 353 claves únicas, 353 propuestas no vacías, cero diferencias respecto al JP recuperado. No se modificó el guion narrativo V32.

## Medición comprobable
Catálogo recuperado: 6108 campos no vacíos, contados por clave. DUNGEON 228/228 y HABIT 125/125 tienen propuesta española (100 % de esos dos subconjuntos, no validación). 353/6108 = 5,78 % de entradas del catálogo con propuesta explícita en V33. Restan 5755 fuera de estos dos TSV. Las 42 filas con marca de revisión especial incluyen la fuente truncada; las restantes propuestas también requieren validación de juego. Los títulos editoriales no prueban que el registro se active en una escena específica.

## Criterios y límites
Mantener Holt, nombres de personajes del guion, Tribunal Demoníaco y Magichange como criterios vigentes, no certificar equivalencia con localización oficial. En HABIT, «Admirador de» es plantilla provisional para 大好き屋, no asignación confirmada de mecánicas. Nombres de clases y títulos derivados requieren cotejo con char.dat/charhelp.dat y diálogo. Las propuestas no son aptas para reinserción directa; no se han medido bytes ni anchura de fuente. El registro 6 de dungeon.dat termina en 戦 en el catálogo; la propuesta completa «combate» es hipótesis por analogía, no reconstrucción verificada de bytes. No se han analizado nuevas cadenas descartadas ni ejecutado PPSSPP.

## Seguimiento de apartados 5–10
Los valores previos 60/75/65/30/0/40 eran estimaciones sin denominador certificado. Se conserva esa condición. Para 6 hay avance material verificable en dos tablas; para 10 se añade la medición de 353/6108 cotejados contra el catálogo (no de exhaustividad binaria). No se incrementan automáticamente 5,7,8,9 ni la auditoría global de extracción. Próximo lote: char.dat/charhelp.dat, magic.dat, mitem.dat e InProgramTxtDB; cotejo de propuestas con diálogos y parche cuando esté identificado.
