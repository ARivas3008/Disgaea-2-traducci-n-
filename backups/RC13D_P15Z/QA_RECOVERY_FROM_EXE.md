# P15Z — Recuperación independiente y diagnóstico de Asamblea

## Recuperación verificada
EXE aportado por el usuario: 31 251 456 bytes, SHA-256 3274c1566e66d9281c80a52c0dd3d8f68e9674d216457fe4cbf44f63a1d41411. Coincide con BUILD_P15Z.json.
ISO JP ULJS00183 original: 854 360 064 bytes, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.
Se recuperaron 70 D2DP1 gzip y dos planes JSON gzip mediante los registros de go:embed del PE, más el manifiesto exacto SHA-256 50c8fdb03f137e3bd404cdc9639751cf6f811a267e308dce446499d897576b9f. Los 58 deltas de overlay coinciden con sus hashes individuales. La ISO base reconstruida y los 21 checkpoints P14 y P15G–P15Z coinciden con los hashes declarados. ISO final 862 767 104 bytes, SHA-256 420edf5e21d20fd80088eb46d8250eda093738e9fa0e35ef99749262c2b8ff4f. Segunda reconstrucción independiente con recover_from_exe.py verificada con el mismo resultado. SHA-256 del script 234118341aeedfe7e2b73776b2a426d09b2287e058b06bc69ada5173a83329d6, blob Git 2be6ce629ac7a50f54efb43c745afbd6d03d8c4f.

Reproducción de desarrollo: python3 recover_from_exe.py <EXE_P15Z> <ISO_JP_original> <ISO_destino_nueva> <carpeta_assets_nueva>. No es un parcheador de distribución; no sobrescribe la ISO original. No requiere los ZIP históricos para reconstruir el juego base. No recupera las fuentes Go originales ni los fixtures de prueba; tampoco ejecuta el flujo DLC.

## PPSSPP real
PPSSPP v1.20.4, Linux AppImage aportada, Xvfb 960×544, OpenGL software y audio dummy (ajuste del entorno de emulación, no de la ISO). Arranque con directorio de usuario limpio; se observó el aviso traducido de Memory Stick, la presentación y el menú principal Empezar/Continuar/Opciones. Se abrió el diálogo de carga sin datos y se retornó al título. Captura local de título SHA-256 0ba31b19f7cfd0da1d09720c7a78d6f1b4749a835d619a6b598279580d25bfcd. No se alcanzaron las escenas de Asamblea, Tribunal o NPC. La captura no se publicó en GitHub.

## Diagnóstico de dos constructores restantes (ELF P15Z exacto)
* 0x08946400: mide el título compuesto en sp+0x90 usando 0x089123a0; 0x0894640c–0x0894641c calcula max(180, medida)+16. 0x08946420–0x08946434 centra respecto a 480 px. Marco llamado en 0x08946450 con y=58, altura=40; título dibujado en 0x08946480 con x+8, y=63. Segundo texto DB 716 en y=80.
* 0x089465a4: mismo cálculo max(180, medida)+16 y centrado; marco llamado en 0x089465f4, y=58, altura=40; título en 0x08946624 con x+8, y=63. Alternativas de estado posteriores dibujadas en y=80. La composición puede incorporar el título WISH2 y sufijos adicionales; falta determinar alcanzabilidad y contratos de buffer por rama.
* El límite horizontal no existe en estos bloques; limitar solamente la anchura no resuelve la segunda fila fija. Se necesita medir cada línea final con la fuente nativa, mantener título y comillas, preservar los textos de estado y el anclaje; comprobar tamaño de buffer, salto nativo y área libre vertical antes de integrar. No se alteró el ejecutable PSP en esta tanda.

## Estado
11/13 consumidores corregidos según P15Z previo; no se incrementa esa cifra. Se verificó arranque y recuperación binaria, no se certifica ejecución en Windows, DLC ni títulos NPC. No se crea P16 ni release definitiva. No se publica ISO o ELF comercial. El respaldo histórico íntegro de 197 miembros y las fuentes completas permanecen pendientes; la recuperación exacta de los recursos embebidos y de la ISO base sí está demostrada.
