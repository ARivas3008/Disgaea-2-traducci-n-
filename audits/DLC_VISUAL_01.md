# DLC visual 01 — ULJS00183

Fuente local ULUS10461.7z: carpeta japonesa ULJS00183, 18 EDAT, 5 variantes binarias únicas, PARAM.PBP. Excluidos los 7 EDAT de EE. UU.
Descompresión de 5 variantes: 21 miembros START y 72 CUTIN por variante. Diferencias gráficas: anm0000.dat, face.dat y tres Cut-in. 22 secciones de animación distintas, 40 planos, 107 combinaciones plano/paleta; 5 retratos distintos y 20 combinaciones retrato/paleta. No se identifican palabras traducibles en estos gráficos; se conservan. Los planos 5920/5921 de paleta plana se inspeccionaron además mediante índices en gris.

## Modificaciones
- sys2.txp: スキップ → OMITIR; trasladado el delta de la edición visual 04 a las cinco variantes EDAT. 2215 bytes diferentes por archivo, segmento 2987 bytes. Descompresión completa verificada: solo cambia sys2.txp; sonido y CUTIN intactos.
- PARAM.PBP: ICON0.PNG 追加配信データ → DATOS ADICIONALES; título SFO → Disgaea 2 Portable - Paquete adicional. Se conserva el logo. Dimensiones 144x80 y longitud PBP 14413 bytes, offsets conservados. Se conserva trailer opaco de 32 bytes, función no determinada.
- 18 EDAT + PBP: hashes destino y reversión verificados. Regeneración local del JSON idéntica al parche.
- ZIP local Disgaea2_DLC_Visual_01.zip SHA-256 b6815e8860bc88d87b35c4316448bb46505426f7f44ae48262fc10090767a0e6. Incluye 9 archivos: parche, aplicador, generador y catálogos. JSON y catálogos extensos permanecen en ZIP local; no se publican paquetes comerciales.

## Uso
Con DLC original japonés extraído, y el JSON acumulado visual 04, Python y Pillow 12.3.0, fuente DejaVu Sans Bold con hash exigido:
```bash
python tools/generar_dlc_visual.py ULJS00183 ruta/parche_visual.json parche_dlc_visual.json
python tools/aplicar_dlc_visual.py ULJS00183 salida/ULJS00183 --patch parche_dlc_visual.json
```
El aplicador admite --reverse, usando un destino nuevo.
No certifica carga en PSP/PPSSPP, no hay betatesting. Los scripts y tablas de sistema del DLC todavía deben integrarse con la traducción consolidada, y queda pendiente cualquier futura propagación de modificaciones de fuentes/interfaz del juego base. Cobertura restringida a los archivos aportados, no a DLC externos no disponibles.
