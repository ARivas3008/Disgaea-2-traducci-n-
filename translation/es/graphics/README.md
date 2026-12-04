# Distribución y continuidad de los lotes visuales 01–02

Los informes de auditoría y edición visual están en [audits](../../../audits).
El commit a1988ef97f5a4793aa51196543a32423b8e3c95d publica nueve archivos del trabajo previo y verifica sus SHA de blob contra los paquetes locales. No sustituye la revisión narrativa posterior.

## Herramientas publicadas
- [Aplicación y reversión](../../../tools/aplicar_parche_visual.py)
- [Auditoría de ISO](../../../tools/auditar_iso.py)
- [Compresor LZS](../../../tools/lzs_encoder.cpp)
- [Rótulos editados](visual02/ROTULOS_EDITADOS.tsv)
- [Noticias](visual02/NOTICIAS_CATALOGO.tsv)
- [QA de texturas](visual02/TEXTURAS_QA.tsv)

## Parche acumulativo
ULJS00183 v1.02, ISO de 854360064 bytes.
SHA-256 original: afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55
SHA-256 destino visual 02: 70bf2554e0b52279f763103b19e1f4c5f2580d8b9f291876847803437302803a.
Los parches JSON de los lotes 01 y 02 están pendientes de transferencia desde los ZIP locales. No están incluidos en este commit. Una vez publicados, el comando desde la raíz será:

```bash
python tools/aplicar_parche_visual.py original.iso visual_es.iso --patch translation/es/graphics/visual02/parche_visual.json
```

El lote 02 sustituye al 01; no aplicar sobre una ISO ya parcheada. No hay betatesting ni traducción integral en estos lotes. No distribuir la ROM ni previsualizaciones con arte original.

## Archivos pendientes de transferencia
Se preparó un ZIP local de 15 archivos pendientes, con el árbol de carpetas del repositorio, instrucciones y manifiesto Git SHA1 de los 24 archivos de origen distribuibles. SHA-256 del ZIP: 9a9acae3d8b30836d4757243c5ea308c86ecab01b53c9cdc3030990e1dc5f8f4.

- audits/recuperacion: AVANCE.tsv, ISO_FILES.tsv, MAPAS.tsv, MAPAS_COMPONENTES.tsv, NISPACK.tsv, README.md, TXP_QA.tsv.
- translation/es/graphics/visual01: CREDITOS_EDICION.tsv, README.md, RECURSOS_QA.tsv, parche_visual.json.
- translation/es/graphics/visual02: MIEMBROS_LZS_QA.tsv, README.md, RECURSOS_QA.tsv, parche_visual.json.

Los dos JSON se conservan con sus hashes de blob originales:
- visual01: 7c1d62ba50e6eb8c73c743926635a55c91e5e1d4.
- visual02: b7c21ca0642cbb83abf83a54ce3b89b829e7829c.

No confundir publicación del informe con publicación del parche.


## Actualización — Visual 04 y DLC visual 01

- [Visual 04](../../../audits/EDICION_VISUAL_NATIVA_04.md): 26 rangos y 216349 bytes distintos, parche acumulativo local. Las 16 ilustraciones prioritarias tienen una decisión editorial, pero solo siete están materialmente resueltas (tres editadas, cuatro conservadas); tres subtítulos y seis lecturas/clasificaciones siguen abiertos.
- [DLC visual 01](../../../audits/DLC_VISUAL_01.md): 18 EDAT japoneses y un PARAM.PBP modificados y verificados estáticamente; 40 planos y cinco retratos diferenciales inspeccionados.
- Desde el commit 90fb643544ba5594ae608bf499bbfcf103f78826 se publica el delta comprimido de sys2.txp, con SHA-256 c46ccd63039484e194db420bc733fa597d8e74931d70434a9edb9924ee5bc491, y el generador admite prescindir del JSON visual base. Se verificó la identidad del blob con el delta local. La nueva ruta de invocación no se ha ejecutado en esta publicación; el generador original fue comprobado en el lote DLC 01.

```bash
python tools/generar_dlc_visual.py ruta/ULJS00183 parche_dlc_visual.json
python tools/aplicar_dlc_visual.py ruta/ULJS00183 salida/ULJS00183 --patch parche_dlc_visual.json
```

Requiere los DLC japoneses originales, Pillow 12.3.0 y DejaVu Sans Bold con el hash requerido por el generador. Los hashes de entrada y salida son obligatorios. El JSON completo y los catálogos extensos permanecen en el paquete local DLC visual 01. No se distribuyen EDAT ni PBP comerciales.

## Pendientes de cierre técnico

- Inspección visual de 565 recursos de animación y 287 mapas, y edición de sus textos identificados.
- Tres subtítulos contextuales, seis lecturas/clasificaciones de ilustraciones y rótulos restantes de interfaz.
- Fuentes nativas para español; sincronización con las copias de interfaz y fuentes de los DLC.
- Subtítulos audiovisuales: revisión, medición e integración de las nueve secuencias PMF.
- Reinserción de narrativa y sistema, incluido DLC. V90-P09 registra 1704/1704 bloques narrativos y 6108/6108 entradas de sistema cotejados; no es certificación de reinserción.
- Consolidación del parche, QA estática, publicación de deltas y manifiestos faltantes. Betatesting excluido de esta fase.

No se asigna un porcentaje visual global sin inventario exhaustivo de textos gráficos.
