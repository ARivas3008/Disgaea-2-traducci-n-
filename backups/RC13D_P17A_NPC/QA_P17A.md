# P17A — concordancia de títulos NPC y estado de cierre

Base P17: dc41df8340b716922cbdd71abe4532fe17c4e98c9bce6fdd53b6b6429a4f4c0d.
Candidata P17A: 3e0e53530f3846b03f1e0106aa4a1c8ac69dd5a36a2f84cb72b15dc438835486 (862769152 bytes).

## Auditoría ejecutada
Se cotejaron por índice los 500 registros de START_JP.LZS/char.dat (246 B) y los 396 de CHAR.DAT (258 B) con la ISO japonesa original (SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55). Los 896 códigos de personaje de +46 coinciden, no hay títulos vacíos ni bytes japoneses residuales detectados en el título expandido (se conservan los códigos españoles de glifo F0). Se identificaron 348 títulos japoneses únicos y 384 grupos por título japonés y código de personaje. Tres grupos presentaban variantes de traducción inconsistentes; tras cuatro correcciones quedan 0 grupos con variantes. Los 84 marcadores de banco, 36 IDs, se mantienen.

| Original | Recurso/índice (base 0) | Antes | Después |
|---|---|---|---|
| 郵便屋 | START char.dat 286 | Cartera | Cartero |
| 郵便屋 | CHAR.DAT 286 | Cartera | Cartero |
| 仙竜 | CHAR.DAT 232 | Dragón asceta | Dragón inmortal |
| 光竜 | CHAR.DAT 235 | Dragón de luz | Dragón luminoso |

Se conserva la terminología de START para los dos dragones y la concordancia de los otros siete registros del mismo grupo de carteros. La selección editorial no constituye aprobación del usuario. Se observaron además las formas Directora competente (START 448) y Administradora de la pensión (START 455), con código 1. El original japonés no explicita el género; no se cambian automáticamente ni se certifica la concordancia narrativa de esos casos.

## Integridad
Se conserva el tamaño, LBA e índice ISO9660 de los 47 archivos. Solo dos archivos presentan cambios; los otros 45 son idénticos byte por byte, incluido EBOOT con las dos rutas P17 y los avances P16A. La descompresión de START verifica que solo cambió el miembro char.dat (SHA 9999ecc30555409daded7eaa46b0b7a1abfed3597560e37f8194f4944df008ca); la recompresión conserva el tamaño original de P17, 4954528 B. CHAR.DAT conserva 102176 B. La lista de 896 registros antes/después confirma exactamente las cuatro diferencias de títulos y ninguna de nombres/códigos.

Se repitieron localmente las simulaciones de P17 usando los nuevos registros: 1792 PASS, 0 FAIL, 7 movimientos de fila A, 51 desplazamientos de ruta B, extremo derecho máximo 464. Llamadas nativas de medida/render son stubs, no equivalen a pantalla real. Se ejecutó la lógica de reconstrucción local y se publicó rebuild.py con hashes fijos; no se volvió a ejecutar la copia remota.

## PPSSPP
P17 (no P17A) llegó al menú principal, seleccionó Empezar y alcanzó el prólogo narrativo traducido en PPSSPP 1.20.4. Captura P17_PPSSPP_prologo.png SHA-256 30b898d6213f803a93d13fea9260902299d5eb6f7ea5518537fce336f64fb00d. La emulación fue extremadamente lenta; no se llegó a las pantallas de títulos de NPC. ULUS10461.7z se inspeccionó con libarchive: contiene DLC JP/US y PARAM.PBP, no una partida guardada. No se utilizó una partida de otra región ni un estado externo.

**Estado:** concordancia estructural y terminológica de los 384 grupos: PASS. Geometría de las dos rutas inventariadas: PASS en simulación. Validación visual de las rutas A/B, ausencia de solapamiento con sprites, títulos arbitrarios y DLC: pendiente. P17A no arrancada aún y no aprobada como release. No se generó un EXE acumulativo. No se distribuyen ISO o ELF completos; el script de reconstrucción es interno y no sustituye al futuro parcheador desde la ISO original.
