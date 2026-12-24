# A09AA experimental — terminología HUD + balance inicial
Base exacta A09Z, no se acumula encima de una ISO ya modificada al instalar.
Aplicar el XDelta acumulativo directamente a la ISO japonesa original SHA-256
afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.

## Correcciones
- state2.txp: el rótulo que antes decía CADENA ahora contiene CADENA / DE COLOR, en dos líneas dentro del mismo rectángulo del HUD. Se conserva el rótulo independiente COLOR que acompaña a otro contador. Los píxeles proceden de las palabras/grafos ya instalados. Mismos índices de 4 bits, paletas, dimensiones y límites; ningún recurso generado por IA.
- sys5.txp: TOTAL COMBO → COMBO TOTAL, según translation/es/graphics/visual02/ROTULOS_EDITADOS.tsv. Se permutan las dos palabras nativas sin modificar el resto de la textura.
- Balance de audio inicial: BGM 4, Voces de escenas 7, Gritos de combate 7, Efectos de sonido 6, escala 0–9. La correspondencia se cotejó con InProgramTxtDB 499–502 en SISTEMA_ES_V79_C.tsv. Antes los cuatro niveles eran 6. Es una elección de balance, no un diagnóstico de mezcla acústica. El código de reproducción, el mezclador, los bancos de audio y la reserva de memoria se conservan. Las partidas con opciones ya guardadas deben seleccionar estas cifras en Opciones para aplicar el mismo balance.
- Se conservan las demás correcciones de A09Z, incluidos cursor de nombres, correcciones de espaciado y reserva SAS.
- No se modificó el DLC A09X previamente entregado; estos cambios afectan al HUD y configuración común de la ISO.

## Revisión visual
Inspección de 131 texturas no clasificadas como retratos bup en TXPPACK.DAT mediante hojas de contacto, con ampliación de las texturas de texto y candidatos. No es una revisión exhaustiva de las animaciones ANMPACK, escenas o vídeos. La tabla AUDITORIA_VISUAL.tsv registra resultados y límites. Las firmas/escritura diminuta de ilustraciones no se sustituyen por textos inventados. La grafía SALTAR puede mantenerse como decisión manual anterior, pero difiere de OMITIR en el catálogo visual; queda señalada para validación. No se reemplaza el logotipo original ni se tocan los créditos sin comprobar la política de localización.

## Reproducción
Usar JP.iso y el XDelta A09Z del usuario (ver hashes), Python 3, numpy, Pillow y g++.
```sh
g++ -O3 exact_lzs.cpp -o exact_lzs
python compose_a09aa.py JP.iso A09Z.xdelta A09AA.xdelta A09AA.iso
python decode_delta.py JP.iso A09AA.xdelta A09AA_verify.iso
cmp A09AA.iso A09AA_verify.iso
```
No se publican ISO, texturas extraídas ni bancos de audio. El parche entregado se conserva en la Biblioteca del proyecto. QA_A09AA.json contiene los hashes y la prueba de arranque en PPSSPP 1.20.4: se inicializaron 3 hilos ATRAC y 1 SAS; 786 llamadas de salida SAS exitosas. No se realizó una escucha comparativa real, una reproducción de la cadena en combate ni una auditoría de cada escena.
