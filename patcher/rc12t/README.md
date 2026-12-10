# RC12T — Instalador acumulativo desde cero (fuentes)
Entrada única ISO japonesa original ULJS00183, 854360064 bytes, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55; DLC japoneses opcionales. Motor RC12P, fuente, capítulos, prólogo y 22 nombres, luego RC12Q-B (30 etiquetas) y RC12R (376 campos). Se verifica el SHA completo RC12P y RC12Q-B antes de tocar los recursos siguientes. Se escribe exclusivamente en staging y se descarta ante error. No requiere una ISO previamente traducida. Los DLC conservan traducción RC12P, no se incluyen los menús nuevos en DLC todavía.

## Compilar (desarrollo, no usuario final)
Requiere Python 3.11+, Go 1.21+ y el ZIP exacto Disgaea2_RC12P_Respaldo_acumulativo.zip (SHA-256 9e477352087963f304e52352e2f0ba1ee58535114cca0b25757b1984ed0c3504). Desde esta carpeta:
```
python build_from_backup.py /ruta/Disgaea2_RC12P_Respaldo_acumulativo.zip /ruta/Disgaea2_RC12T_Parcheador.exe
```
Los 12 deltas se extraen a directorio temporal, se verifica el hash del ZIP completo y delta base, se embeben y se compila Windows x64. El usuario final no necesita Python, Go ni el ZIP de desarrollo.

## Estado y bloqueo
Los enlaces compartidos apuntan al informe y manifiesto de RC12P, no a los binarios. En GitHub no hay releases; los siete artefactos de Actions disponibles son fuentes sin deltas. La búsqueda de adjuntos no recuperó el respaldo ni EXE. La copia local del ZIP JP está incompleta. No se puede compilar la entrega funcional con todos los deltas todavía. Una compilación de control local sin los deltas de la integración fuente pasó compilación Windows x64 y prueba de roundtrip sintético; no se entrega esa compilación incompleta. La integración completa con respaldo, ISO, DLC y prueba real de ventana NPC queda pendiente. No declarar release ni fusionar rama canónica. No publicar ISO/EDAT comerciales.
