# RC12P — integración Go y pruebas de no recorte, 2026-12-09

## Implementación
- assets/names_rc12p.json (blob 2b0b353d42e6bc651ee69670e310e1163fea45b5) incorpora XOR directo original→RC12P, UV y bloque MIPS. SHA-256 del JSON 0e34246f2f13a906eb5eea31f97e444963d6b710128084ca93f4dd16fd28c896.
- names_overlay.go (blob 352f2edb3c05de494e59f2441524526eecd6ef71) localiza TXPPACK/name.txp y EBOOT vía directorios; comprueba integridad ISO/audio, preimagen, cuatro contextos ELF y los otros 19 gráficos. Recompone atlas, valida márgenes y la tabla MIPS, aplica únicamente textura y bloque de 236 bytes y coteja lectura posterior. El llamador usa staging privado; fallo impide publicar salida.
- chapter_overlay.go conserva el manifiesto histórico y el reemplazo del prólogo RC12F. Conserva la función legacy applyChapterISO para actualizador gráfico, añade applyChapterISOWithoutNames para acumulativo, excluye el atlas provisional. engine.go ejecuta esta ruta y applyNamesISO antes de DLC. No reinstala ELF original ni atlas provisional después.
- Se mantienen 22 identificadores, variantes Zenon compartidas, la p aprobada de Papá y Axel corregido. No hay redimensionamiento ni cambio editorial.

## QA real local de la capa Go
Se compiló y ejecutó go test -v con el archivo names_overlay.go y asset cuyos blobs coinciden con GitHub, tests y stub mínimo de bundle/loadChapterRanges. Se usaron TXP JP auténtico (ff90b02a0ee46615a3711318e09f59164c52c1b81faf1b9c6f0451b192d1344c), ELF descifrado auténtico (630631c2df14612c6e005920c128e655894f6f08787ab2a58f022775d6c47a77) y prefijo ISO real. No se compiló el ejecutable Windows completo ni se ejecutó runPatch completo.
- TestNamesManifest PASS. Corrupción de manifiesto rechazada.
- TestRC12P PASS. Reconstrucción TXP e6d75cafd2c788c439b30fe1c0b930d7760adc820720eac6336f885053f50026, rutina 332bdb195042ce44579cc5d9e56e6637286774331af96d77ada2911dd72114eb.
- 22/22 rectángulos con margen transparente en los cuatro bordes, ningún píxel no asignado, ninguna colisión de UV salvo variante Zenon intencional; 88/88 comprobaciones de límites de pantalla; UV coincide byte a byte con tabla MIPS. Rechaza margen cortado y UV alterada, textura/preimagen/contexto corruptos. Idempotencia de textura y renderer PASS. Localización real del miembro 520048640/32848 y EBOOT 65536/1611136 PASS. Rechazo de ISO truncada PASS.
- No se comprobó la ejecución de toda la función applyNamesISO con 19 gráficos reales y un acumulativo completo. No confundir comprobaciones geométricas con GPU/oclusiones reales.

## Prueba diagnóstica PPSSPP 1.20.4
Copia del prefijo original (717085268 bytes; faltan 137274796 de 854360064). Reinserción local de TXP y ELF original descifrado con RC12P, verificación por lectura; SHA-256 copia 6a0593d538dba71e7fc575590a41448ea16a715ec95e98f2eb3356a297b6ff43; ELF b65c0a03c77650282bdd5fe728344432c7f4d5d16ec683e34b6559affce40fcd. Todos los bytes externos a los dos recursos iguales al prefijo original por SHA de rangos. Sin padding, sin bypass de audio, sin distribución ISO/ELF.
Se arrancó RC12P y control JP truncado sin modificar, con idénticos ajustes PPSSPP, Xvfb, software GL y audio SDL dummy. Ambos registraron Booted; ambos informan SOUND_01_JP.DAT y SOUND_02_JP.DAT fuera de ISO; ambos detuvieron emulación por Bad memory access 0a00004c en Ss PlayThrea. No se alcanzaron diálogos. El control reproduce el fallo; no se atribuye al remapeo de nombres, ni se descarta una regresión posterior aún no observable.

## Estado
Capa Go conectada en rama de desarrollo, pendiente prueba de integración acumulativa real y Windows. Siguen faltando assets narrativos y DLC y una ISO completa accesible. Verificar en PPSSPP las 22 identidades, recortes de GPU, retratos, caja, línea base, transiciones, ancho y variantes; no reducir tipografía. Papá aprobado; Axel corregido pendiente de aprobación visual explícita. Mantener la rama canónica sin sustituir recursos hasta la validación correspondiente. release_allowed=false.
