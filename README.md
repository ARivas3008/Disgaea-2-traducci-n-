# Disgaea 2 PORTABLE — Extracción japonesa
Repositorio de trabajo para el proyecto de traducción al español (ULJS00183). El texto se conserva en japonés original CP932, decodificado a UTF-8. Las etiquetas de hablante y los encabezados editoriales no constituyen texto nativo certificado.

## Archivos
- `script/DISGAEA2_Game_Script_JP_DLC.txt`: guion del juego base, modo de アクターレ y DLC japoneses.
- `script/DISGAEA2_System_JP_V3.txt`: catálogo estructurado complementario de sistema e interfaz.
- `script/candidates/`: candidatos de texto del sistema de la extracción inicial, conservados para revisión.

## Auditoría V3
- 67 786 ocurrencias base + 14 490 ocurrencias DLC (incluidas las cinco revisiones binarias): 82 276 verificadas contra bytes originales y CP932.
- 1 704 bloques distintos de diálogo recuperados, 1 704 presentes en el guion, sin bloques recuperados ausentes.
- 1 105 entradas de InProgramTxtDB en el juego base y en cada revisión DLC.
- 31 376 campos estructurados, 6 108 entradas no vacías conservadas en el catálogo por registro y variante; cero errores CP932 en esos campos.
- El guion y el catálogo estructurado se verificaron con hashes Git idénticos a los archivos locales.

## Límites y próximos pasos
No se certifica el 100 % de todos los textos del juego. La cobertura del 100 % se refiere a los bloques previamente extraídos. Quedan por resolver la interpretación completa de los comandos, 88 candidatos descartados por el filtro anterior, los campos de tablas aún no analizados, textos en imágenes y vídeos, atribución de interlocutores, condiciones de activación y correspondencia completa de escenas con la referencia inglesa. No se ha validado todo el juego en PPSSPP. No se incluyen ISO, ejecutables ni paquetes de DLC originales. Los candidatos no deben considerarse traducciones listas para insertar.
