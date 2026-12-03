# V15 — Preparación de cierre de cobertura binaria DLC

Base: 30a8b77277dc0286daefeb721b81d40b2707324b.

Se cruzaron las 120 coordenadas del mapa original de extracción DLC (first_pack 00) con V14 y las 617 intervenciones V12 por sección, registro, evento y offset. Coincidencia documental: 120/120; huella FNV1a32: 506f38bb. Se elaboró el verificador de cabecera y registros de 32 bytes, offsets, rellenos y listas A/B, que registra SHA-256 de archivo y bloque por revisión. El algoritmo de lectura y comparación se probó en un buffer sintético con dos registros y casos negativos. No se ejecutó el CLI contra archivos originales.

## Ejecución

`node tools/verificar_dlc_v15.mjs salida ruta/revision1/talk00.dat ruta/revision2/talk00.dat`

Los inputs deben ser talk00.dat japoneses completos, extraídos de START_JP.LZS de EDAT previamente descifrados por el propietario, con límite final comprobado y procedencia conservada. El verificador no descifra EDAT ni certifica el origen de los inputs. No se presupone que revisiones posteriores tengan los mismos registros/offsets. Se genera evidencia por archivo y bloque y se exige una revisión con 120/120 coincidencias exactas para superar la comprobación canónica. La unión de revisiones se informa por separado. No se afirma interpretación semántica.

## Bloqueo

El archivo ULUS10461.7z no aparece en la lista de adjuntos accesibles y los intentos de ejecutar el entorno local devolvieron error. No se pudo releer el DLC ni recuperar evidencia binaria de la sesión interrumpida. No se incrementa la cobertura binaria: 1584/1704 (92,96 %) heredada de V13; 120 pendientes. No se han alterado ni publicado binarios del juego.
