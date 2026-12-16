# P21-A08E — Terminología global de tutoriales

Decisión explícita del usuario: «Escuchar tutorial», sin artículo, en todos los consumidores de la misma opción. Se conserva A08C como preimagen. 128/128 registros modificados en 17 talk*_jp.dat (51 periódico/registros, 30 Asamblea, 30 Tribunal, 17 cambio de color). Cero apariciones de las dos cadenas anteriores en el SCRIPTPACK autenticado. Longitud fija 46 bytes, relleno de seis espacios nativos, control 14 01 81 45 y NUL final conservados. No se modifican offsets, otros textos ni acciones.

SCRIPTPACK offset ISO 508264448, longitud 3362798.
- SHA preimagen A08C: 1e87b7d03de2d299e334b6dc7825c1bc4946b6e314369e5369ab7d55dd43e3f5
- SHA destino A08E: f13daeed05f5241d385982ce5a26ca930cd8e45b5af1d4edfd458e97b0ab6e86
- Delta D2DP1 gzip: 809 bytes, SHA 64963dc8514db96773563b111650606cd28f111cebd5f300b5a242a4c7c00c0c
- xdelta A08C SHA d884567fd94f827cfe9f8838446fa1ecc28f6d01328cd0017d28a7528e79e9db
- xdelta A08E SHA ac22e0bd31679e40b855a62d1d56882d350471347cd3d5b8214a581c73686a26, 17152859 bytes, 206 ventanas VCDIFF, destino 862769152 bytes.

Se leyó el VCDIFF anterior, se modificaron únicamente las 128 posiciones, se verificó el contenido resultante y la igualdad del mapeo fuera del SCRIPTPACK. Lectura independiente del VCDIFF nuevo coincide con el mapeo compuesto. El xdelta completo se entrega en conversación; el delta específico y este manifiesto se publican en la rama acumulativa. No se ejecutó instalación ISO completa ni PPSSPP. No se han comprobado EDAT externos. A08D, carteles y otras incidencias visuales siguen pendientes. No declarar release definitiva.
