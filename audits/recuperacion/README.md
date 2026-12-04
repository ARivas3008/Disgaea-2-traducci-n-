# Auditoría estática de recuperación de Disgaea 2 Portable
Fuente: ULJS00183, DISC_VERSION 1.02, 854360064 bytes.
SHA-256: afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.
Base editorial: V90-P07 (51e101a344b0ff50eea9460ec0706aecb375a547).
Publicación del informe: https://github.com/ARivas3008/Disgaea-2-traducci-n-/commit/43527d97ad31a2e9aedc8f4485fe0b711f0ca02c

Ejecutar:
    python auditar_iso.py "ruta.iso" resultado
Sin bibliotecas externas; no modifica la ISO. No ejecutar con Python -O, pues las aserciones forman parte de la auditoría.
El reproductor se ejecutó de nuevo y produjo cinco tablas exactamente iguales a las originales. SONIDO_EXTENTS.tsv proviene de esa ejecución.
PMF.tsv e INSCRIPCIONES.tsv son resultados de comprobaciones complementarias; AVANCE.tsv separa estados heredados y verificados.
El ZIP contiene solo herramientas y metadatos, no ROM ni recursos gráficos.
No es un parche ni una certificación de traducción completa. No se realizó betatesting.
