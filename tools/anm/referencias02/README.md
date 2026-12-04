# ANM Referencias 02 — comprobación y delta aislado
Continuidad del extractor ANM; preserva los commits concurrentes V92-C01. Se utilizó la ISO original recuperada en el entorno local. No se dispone de Visual 05/DLC 02 completos.

## QA ejecutada
1396 bloques: 20791 registros sección 0, 98156 sección 1, 212725 composición, 55166 rectángulos y 63231 transformaciones. Sin errores de los límites de referencias verificados. Las secciones 0, 1, 2, 5 y 6 tienen registros de 8, 12, 12, 16 y 16 bytes. La monotonía de sección 0, rangos y enlaces de sección 1 (FFFF centinela) y referencias de composición a rectángulo/transformación se comprueban en cada bloque. Nombres semánticos inferidos, no certificación de ejecución. 380 bloques de textura y CLUT únicos; 364 cumplen todos los límites de rectángulos no vacíos bajo hipótesis banco = byte bajo del primer campo. En conjunto 7515/7879 rectángulos no vacíos de esos bloques cumplen la hipótesis; no generalizar a atlas múltiples.

## Edición real
START_JP.LZS/anm0000.dat, bloque 69, plano 0 (256x256, 4bpp, swizzle). Rectángulo 42, banco 3: CHECK! → ¡MIRA!; rectángulo 46, banco 5: HELP? → ¿AYUDA?. Decisión contextual provisional; tipografía condensada aproximada con DejaVuSansCondensed, cuantizada por alpha a la CLUT original. Se verificó que no solapan otros rectángulos; 730 bytes, 1218 índices distintos; cabecera, paleta, dimensiones, referencias, longitud y píxeles ajenos intactos. El miembro modificado se comprobó localmente por aplicación y reversión exacta de XOR. No se recompresó START ni se escribió ISO. LevelUp tiene recortes animados que requieren tratamiento conjunto; NO DATA sigue sin clasificación definitiva.

```sh
python tools/anm/referencias_anm.py audit original.iso REFERENCIAS.tsv
python tools/anm/referencias_anm.py apply anm0000.dat tools/anm/referencias02/DELTA_ANM_START69.json anm0000_es.dat
python tools/anm/referencias_anm.py apply anm0000_es.dat tools/anm/referencias02/DELTA_ANM_START69.json anm0000_restaurado.dat --reverse
```
Funciones refs/apply probadas sobre los bloques y miembro locales; invocación CLI completa no probada. REFERENCIAS.tsv local 74476 bytes, blob Git 20b143d13282bfabcefd8068bd3f92364cfcc0fa. No distribuir datos comerciales originales. El delta exige la huella del miembro, no se aplica a ciegas sobre otro parche. No betatesting.
