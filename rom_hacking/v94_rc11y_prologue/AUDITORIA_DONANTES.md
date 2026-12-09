# Auditoría de posibles donantes tipográficos
Extracción de solo lectura de las ISO JP y EN ya identificadas en RC11W.

## Atlas 146
ANMPACK.DAT índice 37, anm9001.lzs bloque 0 plano 0, 256×96, 4 bpp, swizzle 1. JP offset 585629696; EN offset 417333248; ambos 16549 bytes comprimidos. Miembro decodificado idéntico SHA256 a09c3cc10e06301fea36a85e3f52462f0ba04f133fd4d5f53d7799aa23b8c107; índices SHA256 1366dfd5277042b9e8680d0ff55e7daa38898929d1a45ab155c9b15c702cddec; CLUT SHA256 7842848a133c533462ba96ad1578b23fb02daaa657dc59a9faed199bad798d0b. Inspección visual: mayúsculas A C D E F G H I L M N O P R S T U V W Y, y dos barras. Sin minúsculas ni alfabeto completo. Estilo ornamental distinto del prólogo; no usar directamente.

## FontB
START_US.LZS contiene fontB.fnt y fontB.ftd (23232 bytes cada uno) y FontB0000.txp (32848 bytes, 512×128, 4bpp). Desentrelazado PSP e inspección visual: A–Z, a–z, números y signos. No se observan vocales latinas acentuadas en esta hoja. START_JP.LZS contiene las tablas y FontB0000.txp y FontB0001.txp (132112 bytes cada uno, 512×512, 4bpp; datos adicionales fuera del plano). FontB tiene aspecto de fuente de diálogo, diferente del lettering redondeado del prólogo anm7101.dat. No se modifica ninguna fuente ni el maestro editorial. No se ha demostrado que exista un alfabeto completo con la misma tipografía del prólogo. Los PNG originales extraídos quedan locales, sin publicar arte comercial. Próxima investigación: localizar otros planos con lettering idéntico mediante cotejo visual de glifos. No se altera la integración acumulativa.
