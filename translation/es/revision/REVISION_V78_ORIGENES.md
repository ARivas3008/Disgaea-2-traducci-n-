# V78 — Auditoría exhaustiva de la cola cultural y procedencia

## Integridad nativa
Se recuperaron 720441619 bytes de la ISO japonesa de un total declarado de 854360064 (flujo ZIP sin fin DEFLATE). El directorio ISO9660 enumera 47 archivos; 45 disponibles completos, SOUND_01_JP.DAT y SOUND_02_JP.DAT incompletos/ausentes. Se descomprimieron START_JP.LZS (SHA-256 16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18) y START_VM_JP.LZS (SHA-256 ff36c5c1434077b86610d259f4a804e0ad5b177b12750941593c97fb9555b465) en Python, se delimitaron las entradas por offsets de fin relativos a la cabecera 16+32*n y se decodificaron las 43 cadenas a partir de los offsets publicados. Sin errores CP932. FNV-1a32 (sobre puntos de código Unicode, no bytes; no criptográfico) de las líneas recurso, registro, offset, japonés separadas por TAB y unidas por LF sin LF final: 9fbc6635, idéntico al cálculo sobre V77 de GitHub. 43 campos en 27 grupos recurso/registro (incluye el duplicado Warslug, por lo que no son 27 alusiones distintas).

## Evidencias nuevas
- ジーンリッチ: término GenRich de Lee M. Silver, Remaking Eden (1997; traducción japonesa 1998), y novela de Kenichi Yamakawa publicada en septiembre de 2001. En char.dat 495 ocupa el rango superior de 量産型兵器, después de サイボーグ, ホムンクルス y バイオロイド. Concepto identificable con fuerte soporte, no cita directa demostrada. https://ci.nii.ac.jp/ncid/BA59046924 ; https://www.gentosha.jp/store/ebook/detail/5228 ; https://www.arsvi.com/b2000/0200ff.htm
- マフージ: juego fonético con 魔封じ (ma-fū-ji), coherente con el efecto de bloqueo de técnicas ド忘れ, corroborado independientemente por discusión japonesa de 2011. Se conserva Olvido para concordar con el estado. No se atribuye a un videojuego externo. https://kako.5ch.io/test/read.cgi/handygrpg/1324998098/
- プリオール: char 146 es el sexto rango de arquera después de Cupido; Prior documentado como equivalente literal frente a Freischutz localizado. El objeto 496 comparte nombre, pero no se demuestra identidad de poseedor.
- ブシロード: religión ficticia que Nippon Ichi documenta en perfiles de Disgaea 1, 3 y D2; la compañía homónima nació en 2007, posterior a los juegos originales. La etimología bushi+road es plausible, no declaración del guionista.
- Du Sanga: antecedente singular en diccionario oficial Toei de Kamen Rider Agito, episodio 35 (30/09/2001). Oishinbo: escena de enfado por fideos fríos documentada en volumen 8 y cobertura Famitsu; no se acredita la cita literal. Fiveman: fórmula lírica cercana, no idéntica, en canción de 1990. Se registran como fuerte o candidata, no origen certificado.
- Tablet of Destinies: el Metropolitan Museum y A. R. George documentan el objeto mitológico, no su préstamo en Disgaea. Dragon Buster: título de Namco de 1985 documentado por RCGS, homonimia no suficiente.

## Anclajes técnicos para futuras pruebas
mitem.dat: registro de 120 bytes, nombre a +0, descripción a +21 respecto al inicio del registro. Campo LE16 +118 candidato gráfico: 34=9100, 39=9100, 52=3410, 67=3510, 70=3560, 88=3890, 110=3850; los dos puños comparten valor. No prueba selección real ni representación. Los registros 312,357,389,496,497,533 tienen valor 0. Se releyeron familias char 146,180,207/377,495; no se infiere una obra por mero nombre de clase.

music.dat: 86 registros de stride 104; 84/85 llevan los pares LE16 85/219 y 86/220 a +8/+10; etiquetas 配信ＢＧＭ１７/１８, títulos Miabel 1/2. SOUND_01_JP.DAT comienza en 654737408 y declara 199557121 bytes; solo 65704211 recuperables. Cabecera de cinco grupos: el grupo 3 (índice cero) empieza a +0x07505800, fuera del flujo disponible. Se leyó DL_JP_17.EDAT (5997404 bytes, SHA-256 c0fc7185c43fc1d7d307e4afe2f1b518ae95a2f4b5e21cd458b5950c6ec232b0); NISPACK incluye sound_02_jp.dat de 155649 bytes, cutinPack.dat y start_jp.lzs. No se demuestra si sus muestras incluyen música de Miabel. No se reprodujo audio ni se comparó melodía.

## Resultado por estado
| Estado | Campos |
|---|---:|
| Confirmado heredado | 3 |
| Formación lingüística identificada | 3 |
| Concepto identificado | 1 |
| Referente interno identificado | 1 |
| Alusión fuerte (no confirmación autoral) | 3 |
| Candidato | 10 |
| Recurrencia y léxico | 10 |
| Abierto visual | 4 |
| Abierto etimología | 2 |
| Abierto fuente | 4 |
| Audio bloqueado | 2 |
| Total | 43 |

100 % de revisión y comprobación binaria de la cola. 8/43 con identificación a nivel de identidad/origen heredado, formación lingüística, concepto o referente interno; no es el mismo criterio que confirmación de una fuente creativa concreta. 23/43 con soporte parcial (incluye recurrencias); 12/43 sin solución suficiente o bloqueados por audio. El indicador estricto previo de 3 campos confirmados no se aumenta artificialmente. Los 40 campos de la cola anterior no se eliminan como universo; los cinco nuevos cierres parciales en distintos niveles no demuestran todas las intenciones de autor. No se puede garantizar 100 % de procedencia específica sin material adicional o confirmación del desarrollador. Se mantienen las decisiones de traducción V77; no se modificó guion, ISO, EDAT ni recursos. No se ejecutó PPSSPP. 
