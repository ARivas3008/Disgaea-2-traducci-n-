# RC13C — Nombres aleatorios: reinserción acumulativa experimental

## Alcance
Se parte de RC13B exacta, SHA-256 401436ac809fe354294b3f648ffa6c25f5b8d7ed4e60ab3e2ad5fea9db8f52c5. No se modifican imágenes, vídeos, fuente RC12Y, banco RC13B ni diálogos anteriores. Localización directa de los 910 nombres del generador: cuatro categorías de 206 y una de 86. Se preserva el orden de las categorías y el orden físico de las cadenas; se recalculan los 910 offsets únicos en ambas copias (NAME.DAT y name.dat de START_VM_JP.LZS). Los nombres propios de identificación incierta se transliteran provisionalmente y los apodos se adaptan al límite nativo de 16 bytes. Revisión editorial pendiente.

## Evidencia binaria
- NAME original SHA-256 98dc90017039e2fca8303df66b61587d753ff44ca52eedde6b1e9b845d2e8072; salida 96ceece07fa1a2c581b641cac9f075f012657d45930bd499dbaa259c6b518bfe.
- Banco de nombres 7483 bytes frente a 9494 disponibles; recurso externo conserva 11324 bytes, interno 11328. Cero caracteres japoneses en los 910 textos decodificados, verificación de cada offset y cadena.
- START_VM salida 1391366 bytes SHA-256 cc81abf717ee426c42fbecb5613224e49b8b8e82c7cae3efafa16bc06c1520a9. Todos los demás miembros idénticos.
- ISO final SHA-256 fde23f09a9f30d5f2d997dacd1e8ab4d2126bc9f63924eecff8df71f92b31c65. Verificación completa de igualdad fuera de los dos recursos y del campo de longitud del directorio ISO.
- Instalación desde original JP con y sin DLC: ambas reproducen el hash final. Los 18 EDAT conservan exactamente los hashes de RC13B y PARAM.PBP permanece idéntico.
- PPSSPP 1.20.4: arranque y menú de opciones visibles, cero coincidencias de los marcadores de error de memoria, ejecución, ISO y ATRAC auditados en esta sesión. Audio dummy. No se ha alcanzado la creación de personajes; no equivale a verificar el generador de nombres o guardado. GUI Windows compilada, no ejecutada en Windows.

## Fuentes y recuperación
Los blobs de este directorio se verificaron idénticos a los compilados: random_names_es.txt 12140e12137e61a8caf4370899a01cedd02aa167; random_names15.go eaed7258477966f885add4305a4597e9ab00d001.
Para integrar en el motor local completo RC13B, copiar ambos a patcher/menus, llamar ApplyNames15 inmediatamente tras ApplyBank14 y antes de los DLC, ajustar etiqueta RC13C y recompilar. La rama remota no contiene todavía bank14.go ni todos los datos necesarios para reconstruir RC13B; no se modifica engine.go remoto con dependencias ausentes. El ZIP local conserva las fuentes y deltas de toda la cadena, incluido RC13B. No se ha transferido el ZIP o el EXE binarios al remoto.
EXE 28029952 bytes SHA-256 efb014991dff305d2a4e93b229b873c4898aa369b8c8f93259691f4250a32bdc.
ZIP 28418044 bytes SHA-256 52f12bf0cd4f675c30a392f4faf6d182e10616d9e9dea0c4f99765d3aacea390.

## Próxima auditoría
En .data del EBOOT se encontraron 62 candidatos CP932 con filtro conservador: 59 relacionados provisionalmente con la entrada japonesa/diccionario y tres cadenas de otro tipo (0x16faac マナ, 0x17040c 天に昇る, 0x17d0a8 どうしようもないクズ). No se han demostrado sus consumidores ni se han traducido. No es un censo exhaustivo. START_VM2_JP.DAT y START_VM2_JP.LZS contienen anm0001.dat; esto no prueba ausencia total de texto embebido. El maestro histórico registra 13 secciones sin bloque nativo confirmado. Pendientes tutoriales, rutas de renderizado/medición del banco RC13B, símbolo de habilidades, teclado y otros recursos no inventariados. Imágenes/vídeos excluidos. No declarar cero japonés global ni promover release definitiva.
