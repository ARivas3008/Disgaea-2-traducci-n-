# RC12T — Instalador acumulativo desde cero (fuentes)
Entrada única ISO japonesa original ULJS00183, 854360064 bytes, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55; DLC japoneses opcionales. Motor RC12P, fuente, capítulos, prólogo y 22 nombres, luego RC12Q-B (30 etiquetas) y RC12R (376 campos). Se verifica el SHA completo RC12P y RC12Q-B antes de tocar los recursos siguientes. Se escribe exclusivamente en staging y se descarta ante error. No requiere una ISO previamente traducida. Los DLC conservan traducción RC12P, no se incluyen los menús nuevos en DLC todavía.

## Compilar (desarrollo, no usuario final)
Requiere Python 3.11+, Go 1.21+ y el ZIP exacto Disgaea2_RC12P_Respaldo_acumulativo.zip (SHA-256 9e477352087963f304e52352e2f0ba1ee58535114cca0b25757b1984ed0c3504). Desde esta carpeta:
```
python build_from_backup.py /ruta/Disgaea2_RC12P_Respaldo_acumulativo.zip /ruta/Disgaea2_RC12T_Parcheador.exe
```
Los 12 deltas se extraen a directorio temporal, se verifica el hash del ZIP completo y delta base, se embeben y se compila Windows x64. El usuario final no necesita Python, Go ni el ZIP de desarrollo.

## Estado RC12T — 2026-12-10
El usuario adjuntó el ZIP RC12P exacto y su EXE anterior; ambos SHA-256 coinciden con el informe histórico. Se recuperaron 12 deltas y se compiló la GUI Windows x64 autónoma con Go 1.23.2 (CGO=0, sin Python, Go ni C++ necesarios para el usuario). El ZIP de respaldo RC12T se entrega al usuario y contiene fuentes exactas compiladas, deltas, manifiestos y QA. No se publican ISO, EDAT ni deltas grandes en GitHub.
- EXE Disgaea2_RC12T_Parcheador_Acumulativo.exe: 27164672 bytes, SHA-256 1c8a00dddb3f207ba2a60ecd82dd0bebab9a6fd255a3602dec97cbaf49f6e030.
- ZIP Disgaea2_RC12T_Respaldo_Acumulativo.zip: 24686334 bytes, SHA-256 fbb1566274a2ea4f26e951fba1762ad4bf55a4a4967dc54c425b12e070b58096.
- Pruebas Go locales: 6/6 PASS, incluyendo 18/18 DLC originales regenerados y comprobados por hashes, PARAM.PBP, rechazo de entrada inválida, recompresión original exacta, recuperación de START RC12P y RC12Q-B y nueva integración NPC.
- START RC12T: 4965372 bytes, SHA-256 5e91aab7a3b5401a726fcf6c74f6963bc5ab800889003cabb54bcab4df266d72. Capacidad 5012594; margen 47222 bytes. CHAR interno y externo coinciden con hashes del diagnóstico RC12R. Los demás miembros START permanecen idénticos al checkpoint RC12Q-B. El motor verifica los SHA completos originales y de los checkpoints RC12P/Q, el START final exacto y la predicción del SHA de toda la salida preservando bytes externos a los tres rangos autorizados.
- No se realizó instalación integral nueva ni prueba PPSSPP/Windows real: el archivo JP disponible está truncado, aunque fue posible reconstruir los recursos exactos requeridos con el prefijo y deltas verificados. No se creó una ISO rellenada ni se desactivaron los controles de hash. La ventana NPC todavía no ha sido validada visualmente. DLC conservan RC12P; nuevos menús y NPC no integrados en DLC.
- Entrega experimental, release_allowed=false. No fusionar rama canónica sin aprobación y QA completo.
