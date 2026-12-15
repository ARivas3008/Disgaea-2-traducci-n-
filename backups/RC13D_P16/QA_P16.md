# RC13D-P16 — candidata experimental de carteles
Base exacta P15Z: 420edf5e21d20fd80088eb46d8250eda093738e9fa0e35ef99749262c2b8ff4f.
Salida ISO: 7b11f5fa4003f58b8e5234f290e05df528b24388a1340aeaee81f8d2320cf020 (862767104 bytes). Reconstrucción independiente idéntica.
EBOOT salida: 148afe2aba98833ffb47f0f0dec6530192813fa591754dbd900dec8008c2e75a.
Plan publicado: blob a598fc052fb0560fc63df8fdcf95a38790ec1171; fuente layout.s: blob d99cb5f37bf3acdde6d7857e17eee695bed813fe, ambos idénticos a los locales. Se corrigió un error de transcripción base64 en el primer commit del plan.
## Alcance
- WISH.dat: 81 registros, 62 referencias; WISH2.dat: 62 registros, 25 referencias.
- Dos constructores en 0x08946400 y 0x089465A4. Rutina nueva en 0x08d45c00, cuarto PT_LOAD experimental; se amplía EBOOT dentro del espacio existente y se actualiza tamaño ISO9660.
- Conserva dibujado original, medición proporcional para textos directos, tabla de 87 referencias de P15Z. Dos referencias 1619/1621 divididas por espacios, sin abreviar. Posición y altura de marco adaptadas; fila secundaria e indicador desplazados 17 px cuando corresponde.
- 717 casos de simulación MIPS con rutinas nativas sustituidas por stubs, 10 casos multilínea, máximo 450 px entre los casos examinados. No equivalen a pruebas en PSP. Se verifican casos de sufijo conocidos y ramas; no se certifica alcanzabilidad de todos los estados reales.
- PPSSPP 1.20.4 Linux: arranque, introducción y menú principal alcanzados. No se han visto los dos carteles en la escena real. La nueva zona ELF no tiene certificación de seguridad de memoria durante todo el juego. Referencias desconocidas y DLC pendientes. No se modificó globalmente la fuente ni el banco.
## Reproducción interna
Aplicar apply_plan.py a la ISO P15Z exacta reconstruida con el ejecutable acumulativo del usuario y el procedimiento de recuperación anterior. Esta herramienta es exclusivamente de desarrollo, no un parcheador de distribución. No hay nuevo EXE autónomo acumulativo P16; no se ha probado Windows, NPC, DLC ni las escenas reales de Asamblea. No aprobar como versión estable. No distribuir ISO ni EBOOT completos.
