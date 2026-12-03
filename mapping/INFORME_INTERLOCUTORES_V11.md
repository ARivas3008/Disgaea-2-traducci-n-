# V11 — Revisión de interlocutores

Se conserva V10 como fuente y se superpone la revisión por archivo, registro, offset, línea y turno. No se modificó el texto japonés ni el español. Se revisaron las 353 filas de la cola V10; 268 de las 305 originalmente pendientes quedan sustentadas según el criterio textual V10 y 48 de 48 inferencias heredadas se corroboran textualmente. Total: 1625/1662 = 97.77 %. No equivale a certificación de nombre individual o validación de PPSSPP.

Estados: {"IDENTIDAD_TEXTUAL":237,"SISTEMA_ACOTACION":3,"ROL_TEXTUAL":45,"MIXTO_DESGLOSADO":31,"PENDIENTE_NOMBRE_INDIVIDUAL":13,"PENDIENTE_REVISION":24}.

## Evidencia nativa
ISO japonesa extraída localmente. SCRIPTPACK.DAT NISPACK, 34 entradas, SHA256 9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812. START_JP.LZS SHA256 16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18; flujo descomprimido 9809296 bytes, SHA256 0b56c023a10daab416adcc0e09f7a9ef65f82aab751df1c4d119cc590d1d3d4a. Localizado talk00.dat por cabecera 1988 registros a 0x842f30 del flujo, confirmado por offsets V10 y cadenas CP932; tabla de registros con paso 32 bytes, base de comandos 0xF888. Selector 05 seguido de uint16 LE; 850/860 en juez Toro/Kuro, 220 Marjoly, 230 Priere, 640 Nijiranger rojo y otros selectores de Asamblea. No se valida el retrato en pantalla. No se extrajo el binario DLC. Los candidatos de niños 3025/3026 y 2983 requieren confirmación de identidad individual; no se convierte un candidato en nombre definitivo por orden de mención o reutilización de rostro.

## Archivos
- INTERLOCUTORES_REVISION_V11.tsv: delta completo, 353 registros con columnas V10 preservadas y decisión V11.
- INTERLOCUTORES_PENDIENTES_V11.tsv: casos no cerrados.
- INTERLOCUTORES_SEGMENTOS_V11.tsv: separación de narración, llamada, votos y sonido por línea JP.

## Limitaciones
Roles colectivos, menús, avisos y voces anónimas cuentan como naturaleza/función sustentada, no nombre individual. Las etiquetas previamente heredadas fuera de la cola siguen sin auditoría integral. Los dos bloques mixtos adicionales (8405 y 12813) llevan límites en la evidencia del delta. No se modifica el guion ni se parchea la ISO.
