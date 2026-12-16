# Registro maestro de localización gráfica — Disgaea 2 Portable (JP → ES)

**Última actualización: 2026-12-15. Rama acumulativa: `rc12u-espaciado-nativo`. Base acreditada: RC13D-P14.**

Este es el listado vivo y canónico de seguimiento de recursos gráficos no audiovisuales. Cada nueva edición debe actualizar esta misma tabla y subir los cambios a la misma rama junto con su delta reversible, código y QA. Solo los recursos con integración acumulativa acreditada cuentan como traducidos. La aprobación del usuario y la comprobación en PPSSPP son estados independientes; no se presume ninguna de ellas. No se permiten imágenes generadas por IA: edición directa de los recursos originales, respetando dimensiones, paleta, transparencia y estructura. No publicar ISO ni arte comercial; conservar deltas y hashes.

## Resumen inicial

| Estado | Entradas |
|---|---:|
| INTEGRADO_ACREDITADO | 20 |
| BINARIO_AISLADO_OK | 9 |
| PENDIENTE_INTEGRACION | 57 |
| CONSERVAR_PROPUESTO | 10 |
| REVISAR_CORRESPONDENCIA | 0 |
| REVISAR_LECTURA | 11 |
| Total de filas individualizadas (sin fuentes, mapas ni DLC agrupados) | 107 |

El catálogo entregado contiene 80 fichas (19 TXP, 39 ANM y 22 créditos). Este registro parte de las fuentes disponibles en GitHub y también incorpora recursos a conservar fuera del catálogo. Se reabrió INDICE.tsv del ZIP: se conciliaron los 80 identificadores y páginas (3–82), incorporando bg515.txp. Los otros siete candidatos son recursos adicionales de las auditorías históricas. No calcular porcentaje global ni confundir atlas únicos, ocurrencias físicas y rótulos. Los créditos 325/326 no requieren traducción lingüística según el catálogo. Los vídeos se excluyen.

## Estados y flujo obligatorio

- `PENDIENTE_INTEGRACION`: propuesta o edición histórica sin acreditación acumulativa.
- `REVISAR_LECTURA` / `REVISAR_CORRESPONDENCIA`: texto, uso o equivalencia por confirmar.
- `CONSERVAR_PROPUESTO`: símbolos, marcas, nombres propios u otros elementos sin traducción lingüística; confirmar si procede.
- `EDITADO_NATIVO`: PNG editado con método reproducible y verificación de píxeles.
- `BINARIO_AISLADO_OK`: reinserción en ISO de control comprobada; NO cuenta como traducido.
- `INTEGRADO_ACREDITADO`: reinserción en acumulativo demostrada por manifiesto y QA; conservar hash y versión. Registrar aparte PPSSPP (pendiente/OK/error) y aprobación (pendiente/aprobado/rechazado).

Para cada actualización: mantener ID estable; comprobar original JP y referencia EN; registrar texto ES, rectángulos y miembro/bloque/plano; registrar SHA-256 original/destino y delta; comprobar todas las copias, lectura posterior, no alteración externa y arranque; probar en escena PPSSPP; actualizar estado, versión, evidencia y fecha en esta tabla; subir a la rama acumulativa. Solo lo aprobado pasa a la rama de integración designada. Si falla alguna prueba, mantener el último estado acreditado y anotar el bloqueo. No cambiar los IDs ni contabilizar copias como nuevas traducciones.

## 1. Integración acumulativa acreditada (P14)

| Recurso | Texto / contenido | Estado | PPSSPP | SHA-256 destino esperado |
|---|---|---|---|---|
| anm7101.dat/block1/plane0 | Prólogo RC12F | INTEGRADO_ACREDITADO | Prólogo comprobado históricamente | `b42fcd5829a0f24c9e4143a22cf490d41a1ad746fd3b7cf73eeeff128d086d36` |
| anm8448.dat/block5/plane0 | FIN | INTEGRADO_ACREDITADO | Pendiente por escena | `7c5d02fd645fc5e3305ce7e37be24bae0f0b8c2b2bbfda2b31b7aa96bc91d6d0` |
| bg110.txp | La hija única del rey demonio | INTEGRADO_ACREDITADO | Pendiente por escena | `93405d9274b6a03ce430aa099075ea6f0cb170032f1dd259d3b3ab19a7118b04` |
| bg120.txp | Rozalin, la mentirosa | INTEGRADO_ACREDITADO | Pendiente por escena | `7e79b8765ef3aa3145c74b0548ad6242380a79cf8f16c285498e8d7006320a79` |
| bg130.txp | Desciende la deidad demoníaca | INTEGRADO_ACREDITADO | Pendiente por escena | `33b879b1e9f9a5029d812b137098d2a9c3a2cce757f08331d202af0008e95724` |
| bg140.txp | El plan secreto de Axel | INTEGRADO_ACREDITADO | Pendiente por escena | `f7b4f51aaac460659086a51560c4639242c58e6ee282490a8ba1c05e2a22991c` |
| bg150.txp | Una promesa torpe | INTEGRADO_ACREDITADO | Pendiente por escena | `efd5813fd2e89661b554fd4a55937ce1bc7526118ee6b028267d8ff7f29739be` |
| bg160.txp | El coliseo | INTEGRADO_ACREDITADO | Pendiente por escena | `aafb8f4341c1cef70c4447cf5bcf2e24e9fe30192a43f5d7c20a4f82a077f0e4` |
| bg170.txp | El torneo de las dudas | INTEGRADO_ACREDITADO | Pendiente por escena | `4155632e67b473828bdac4ae6469eae880ecf4e42d3910e4c477dc4735940502` |
| bg180.txp | ¡¡Aparece el rey demonio Zenon!! | INTEGRADO_ACREDITADO | Pendiente por escena | `fba0248ebc0cf6124b1fed7f6bb81ebdca8736660bab22258f10d1bca3202ede` |
| bg190.txp | Invocación del rey demonio | INTEGRADO_ACREDITADO | Pendiente por escena | `da4e40de550efb444cdea7bc61f002118fff2b4066057a572d89aec8c5ee6f45` |
| bg200.txp | Dos ninjas | INTEGRADO_ACREDITADO | Pendiente por escena | `8cbe028ad2e92ccd047d6c131dadbd2313aadd5ebbc20961dc93e161d70ca30b` |
| bg210.txp | El despertar | INTEGRADO_ACREDITADO | Pendiente por escena | `57a7d296a4bab97d39641f738310fd5f272ac2c7771ed3ff89035c05cf96b583` |
| bg220.txp | La toma del castillo de Zenon | INTEGRADO_ACREDITADO | Pendiente por escena | `d929733d886dbc4479edb4b361b0a6885a5189db4ed8636538a6cdfb72f949c9` |
| bg230.txp | La verdad | INTEGRADO_ACREDITADO | Pendiente por escena | `043fa507d47cf88cc6a610a7ef6b3c0a802bb828f58b3da67979738d935a55c9` |
| bg810.txp | Escuadrón Maligno Akuranger | INTEGRADO_ACREDITADO | Pendiente por escena | `4ef7306786515cf50fbd32f9b33ce38d576f0642e193cfce16832e6f894b1c4b` |
| bg820.txp | Makai Wars | INTEGRADO_ACREDITADO | Pendiente por escena | `1b0c04d326cfd326fee7afceb25f4ba13592f085055b2293cd6d3b60e1bfc359` |
| bg830.txp | Espectáculo con cena | INTEGRADO_ACREDITADO | Pendiente por escena | `d546ee8212880357be34749714b9b88f47a2a3f477d5d2601d69174499710054` |
| bg840.txp | ¡Héroe oscuro! | INTEGRADO_ACREDITADO | Pendiente por escena | `e1ae5e8792b21e2ef186bc4dcf0a234298c6370b37301ca40d30b67be56eff8e` |
| name.txp | 22 IDs de interlocutores | INTEGRADO_ACREDITADO | Adell/Mamá comprobados históricamente; resto pendiente | `e6d75cafd2c788c439b30fe1c0b930d7760adc820720eac6336f885053f50026` |

Los hashes son los destinos documentados en la cadena acumulativa, no mediciones nuevas de la ISO P14. Fuente tipográfica FontB0001.txp, fontB.fnt y fontB.ftd: integrada por motor, seguimiento independiente; no sumar al total de rangos gráficos de arriba.

## 2. Atlas ANM y créditos

| ID | Contenido | Ocurrencias documentadas | Estado actual | Evidencia / observación |
|---|---|---|---|---|
| Atlas 22 | Mensaje de espera | 1 comprobada; otras copias por cotejar | BINARIO_AISLADO_OK | Por favor, espere un momento. anm7710.dat bloque 0 plano 0. [Delta, capa y QA](../../../rom_hacking/v94_rc13d_layout/atlas22_native/README.md). 3127 bytes; P14 y PPSSPP pendientes. |
| Atlas 23 | Usagi / Pleinair | 8/8 documentadas | BINARIO_AISLADO_OK | Rótulos oficiales US reutilizados, no redibujar. [Capa y QA](../../../rom_hacking/v94_rc13d_layout/tv_presenters_native/README.md). P14/PPSSPP pendientes.  Auditoría CLUT 15/12: Tabla 1 para mesa y placas, ya usada en el delta anterior.  [PNG EN completo respaldado](../../../rom_hacking/p14_manual/recursos_sin_edicion/reutilizables_EN/p023_Atlas_23_CLUT1_B0.png). |
| Atlas 24 | ニュース速報 / 武闘会、優勝者が決定！！ | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04  Auditoría CLUT 15/12: Tabla 2 recomendada para titular. |
| Atlas 25 | Satelai TV; logo | 14 | CONSERVAR_PROPUESTO | CONSERVACION_PROPUESTA_MARCA — Logotipo Satelai TV; marca no traducida, uso no certificado |
| Atlas 37 | LIVE → EN VIVO | 4/4 documentadas | BINARIO_AISLADO_OK | p025; edición del usuario, CLUT original, 982 bytes por plano; prueba conjunta 22+142+37 OK. [Delta, capa y QA](../../../rom_hacking/v94_rc13d_layout/atlas37_native/README.md). P14 y PPSSPP pendientes. |
| Atlas 38 | Usagi / Pleinair | 5/5 documentadas | BINARIO_AISLADO_OK | Rótulos oficiales US reutilizados, no redibujar. [Capa y QA](../../../rom_hacking/v94_rc13d_layout/tv_presenters_native/README.md). P14/PPSSPP pendientes.  Auditoría CLUT 15/12: Tabla 1 recomendada para mesa y placas.  [PNG EN completo respaldado](../../../rom_hacking/p14_manual/recursos_sin_edicion/reutilizables_EN/p026_Atlas_38_CLUT1_B0.png). |
| Atlas 39 | ニュース速報 / お手柄ヒーロー登場！ | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04  Auditoría CLUT 15/12: Tabla 3 recomendada para titular. |
| Atlas 88 | 有罪 | 2 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_PROVISIONAL_COMPOSICION |
| Atlas 142 | Símbolo misterioso / Rostro aterrador / Brazo poderoso (100 millones de CV) / Cobarde / Gente que huye despavorida | 1 coincidencia binaria directa; copias comprimidas por cotejar | BINARIO_AISLADO_OK | p029; anm7211.dat bloque 0 plano 0. [Delta, capa y QA](../../../rom_hacking/v94_rc13d_layout/atlas142_native/README.md). 3698 bytes; prueba conjunta con atlas 22 OK; P14 y PPSSPP pendientes. |
| Atlas 144 | ニュース速報 / 伝説の魔王ゼノンが実在 / 環境破壊 | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04  Auditoría CLUT 15/12: Tablas 3 y 4 para los dos titulares. |
| Atlas 146 | Alfabeto latino; glifos | 2 | CONSERVAR_PROPUESTO | CONSERVACION_PROPUESTA_GLIFOS — Alfabeto latino aislado; no palabras |
| Atlas 171 | ニュース速報 / 話題の超大作、またしても頓挫 | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04  Auditoría CLUT 15/12: Tabla 3 recomendada para titular. |
| Atlas 213 | 難易度 / estrella | 2 | PENDIENTE_INTEGRACION | EDITADO_PROVISIONAL_COMPOSICION — DIFI/CUL/TAD; 2 copias; estrella preservada |
| Atlas 223 | 力が欲しいか; tres líneas | 3 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_AISLADA |
| Atlas 235 | Confession → Confesión | Por cotejar | PENDIENTE_INTEGRACION | Propuesta documentada en catálogo JP/US/ES; no es atlas 22. |
| Atlas 239 | 今週のピックアップ / cartel cinematográfico fragmentado | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM07 — Cabecera y titular editados; fondo restaurado localmente |
| Atlas 248 | 仮; marcas en panel | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM07 — ANM07 texto editado |
| Atlas 297 | FIRE! / LOCK ON / marcas | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM07 — ANM06 combate |
| Atlas 309 | ダロス大河 / LIVE | 2 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04 |
| Atlas 313 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 314 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 315 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 316 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 317 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 318 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 319 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 320 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 321 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 322 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 323 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 324 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 325 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | CONSERVAR_PROPUESTO | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible  Revisión JP/US: solo nombres propios, RGBA idéntico; no requiere traducción.  [PNG EN completo respaldado](../../../rom_hacking/p14_manual/recursos_sin_edicion/conservar_sin_edicion/p073_Atlas_325.png). |
| Atlas 326 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | CONSERVAR_PROPUESTO | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible  Revisión JP/US: solo nombres propios, RGBA idéntico; no requiere traducción.  [PNG EN completo respaldado](../../../rom_hacking/p14_manual/recursos_sin_edicion/conservar_sin_edicion/p074_Atlas_326.png). |
| Atlas 327 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 328 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 329 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 330 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 331 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 332 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 333 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 334 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | PENDIENTE_INTEGRACION | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO — 3 copias exactas en fuente; delta previo no disponible |
| Atlas 360 | 緊急速報 / 魔王ゼノン倒される！！ | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04  Auditoría CLUT 15/12: Tabla 3 recomendada para titular. |
| Atlas 385 | Claqueta PLASMA HEART; compartida START | 2 | PENDIENTE_INTEGRACION | PARCIAL_CLAQUETA_EDITADA — Campos editados en dos copias base y 18 DLC; firma conservada; lectura de campos ocultos no certificada  Auditoría CLUT 15/12: Tabla 0, banco 2 para claqueta legible; preservar variantes. |
| Atlas 393 | ニュース速報 / 魔王ゼノン復活！ | 2 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04 |
| Atlas 394 | Axel / Pleinair | 3/3 documentadas | BINARIO_AISLADO_OK | Rótulos oficiales US reutilizados, no redibujar. [Capa y QA](../../../rom_hacking/v94_rc13d_layout/tv_presenters_native/README.md). P14/PPSSPP pendientes.  Auditoría CLUT 15/12: Tabla 1 recomendada para mesa y placas.  [PNG EN completo respaldado](../../../rom_hacking/p14_manual/recursos_sin_edicion/reutilizables_EN/p042_Atlas_394_CLUT1_B0.png). |
| Atlas 469 | Nota manuscrita; ¡U-una cámara! (lectura provisional) | Por cotejar | REVISAR_LECTURA | p043; anm7311.dat bloque 0 plano 0, según INDICE.tsv. |
| Atlas 470 | 今週のピックアップ / ヴェルダイムが、いま一番熱い！！ | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM07 — Cabecera y titular editados; fondo restaurado localmente |
| Atlas 475 | Congratulations! | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM07 — ANM07 texto editado |
| Atlas 476 | Pleinair | 1/1 documentadas | BINARIO_AISLADO_OK | Rótulos oficiales US reutilizados, no redibujar. [Capa y QA](../../../rom_hacking/v94_rc13d_layout/tv_presenters_native/README.md). P14/PPSSPP pendientes.  Auditoría CLUT 15/12: Tabla 1 recomendada para mesa y placas.  [PNG EN completo respaldado](../../../rom_hacking/p14_manual/recursos_sin_edicion/reutilizables_EN/p046_Atlas_476_CLUT1_B0.png). |
| Atlas 477 | ニュース速報 / 裏マップ完全制覇！！ | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04  Auditoría CLUT 15/12: Tabla 2 recomendada para titular. |
| Atlas 479 | ニュース速報 / ヴェルダイムで武闘会開催！ | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04  Auditoría CLUT 15/12: Tabla 2 recomendada para titular. |
| Atlas 507 | ニュース速報 / 食品偽装疑惑、明るみに | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04  Auditoría CLUT 15/12: Tabla 3 recomendada para titular. |
| Atlas 510 | Axel / Pleinair | 1/1 documentadas | BINARIO_AISLADO_OK | Rótulos oficiales US reutilizados, no redibujar. [Capa y QA](../../../rom_hacking/v94_rc13d_layout/tv_presenters_native/README.md). P14/PPSSPP pendientes.  Auditoría CLUT 15/12: Tabla 1 recomendada para mesa y placas.  [PNG EN completo respaldado](../../../rom_hacking/p14_manual/recursos_sin_edicion/reutilizables_EN/p050_Atlas_510_CLUT1_B0.png). |
| Atlas 518 | 決可否 / 賛成 / 反対 / 暗黒議会 | 1 | PENDIENTE_INTEGRACION | PROVISIONAL_COMPOSICION_ANM06 — Votos, placa, APROB/RECHAZ+ADO; composición sin certificación |
| Atlas 519 | Símbolos y Z de sueño | 1 | CONSERVAR_PROPUESTO | CONSERVACION_PROPUESTA_SIMBOLOS — Iconos y Z de sueño, sin texto inequívoco |
| Atlas 523 | Carteles escolares | Por cotejar | REVISAR_LECTURA | p052; anm7111.dat bloque 0 plano 2 según INDICE.tsv; lectura no certificada.  Auditoría CLUT 15/12: Tabla 2: ilustración de colores naturales; catálogo anterior tabla 0. |
| Atlas 524 | ニュース速報 / 元・ダークヒーロー殺害される！ / 最近の子供たちの一般常識 | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_ANM03_04  Auditoría CLUT 15/12: Tablas 3 y 4 para los dos titulares. |
| Atlas 535 | Carta Hanako página 1 | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_AISLADA |
| Atlas 536 | Carta Hanako página 2 | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_AISLADA |
| Atlas 552 | Trazos manuscritos amarillos; lectura incierta | 1 | REVISAR_LECTURA | CANDIDATO_REVISION_DETALLE |
| Atlas 584 | Doce nombres geográficos | 1 | PENDIENTE_INTEGRACION | EDITADO_NATIVO_ISO_AISLADA |
| Atlas 739 | Marcador rojo NO | 1 | CONSERVAR_PROPUESTO | JP/US idéntico; NO también es español; función técnica pendiente de confirmar.  [PNG EN completo respaldado](../../../rom_hacking/p14_manual/recursos_sin_edicion/conservar_sin_edicion/p058_Atlas_739.png). |
| Atlas 846 | LevelUp / CHECK! / HELP? / NO DATA; edición previa parcial | 1 | PENDIENTE_INTEGRACION | PARCIAL_START_REINSERTADO — NIVEL ↑, ¡MIRA!, ¿AYUDA? integrados base y 18 DLC; NO DATA rect1 tiene 1 referencia; clasificación pendiente |
| Atlas 847 | Marcas junto a cofres; lectura incierta | 1 | REVISAR_LECTURA | CANDIDATO_REVISION_DETALLE — Cotejo pendiente / conservar si no lingüístico |

Atlas 238 (FIN) y 388 (prólogo) ya figuran en sección 1; no duplicar sus rangos. Los 22 atlas de créditos 313–334 corresponden a 66 planos en tres copias. Los estados históricos no acreditan integración P14. PPSSPP y aprobación actuales pendientes salvo evidencia indicada.

## 3. Texturas TXP y fondos

| Recurso | Texto / contenido | Estado actual | Observación |
|---|---|---|---|
| bg001.txp | PRESENTS → PRESENTA | PENDIENTE_INTEGRACION | Edición histórica; cotejo P14 pendiente.  Aporte manual terminado y registrado; bytes y reinserción aún no acreditados.  Archivo manual completo respaldado en rom_hacking/p14_manual/aprobadas, sin cambiar estado de integración. |
| bg121.txp | Señal distante; no se distingue texto inequívoco. | REVISAR_LECTURA | PENDIENTE_LECTURA; Señal distante; no se distingue texto inequívoco. |
| bg301.txp | I ♥ AKUTARE → YO ♥ AXEL | PENDIENTE_INTEGRACION | EDITADO; Cartel de admiradores; se conserva el corazón. |
| bg302.txp | なぞの模様 / 怖い顔 / 強い腕（一億馬力） / ヘタレ / 逃げ惑う人たち → Símbolo misterioso / Rostro aterrador / Brazo poderoso (100 millones de caballos de fuerza) / Cobarde / Gente que huye despavorida | PENDIENTE_INTEGRACION | SUBTITULO_PENDIENTE; Cinco anotaciones con flechas; p011. Misma ilustración que atlas 142, textura independiente aún sin editar. |
| bg307.txp | そのまましばらくお待ちください → Por favor, permanezcan a la espera. | PENDIENTE_INTEGRACION | EDITADO; Mensaje de espera; restauración local y banda de contraste. Cotejar relación con atlas 22; no asumir misma textura. |
| bg311.txp | Flechas y señales iconográficas; sin texto identificable. | CONSERVAR_PROPUESTO | CONSERVAR; Flechas y señales iconográficas; sin texto identificable. |
| bg312.txp | Carteles escolares: trazos japoneses visibles; lectura íntegra no certificada. | REVISAR_LECTURA | PENDIENTE_LECTURA; Carteles escolares: trazos japoneses visibles; lectura íntegra no certificada. |
| bg313.txp | Ilustración con detalles diminutos; no se identifica texto inequívoco. | REVISAR_LECTURA | PENDIENTE_LECTURA; Ilustración con detalles diminutos; no se identifica texto inequívoco. |
| bg314.txp | カ、カメラだ → ¡U-una cámara! | REVISAR_LECTURA | SUBTITULO_PROVISIONAL; Nota manuscrita: lectura compatible, no certificada. |
| bg315.txp | おさいふいっぱいクイズ アップダウンQ → Concurso del bolsillo lleno: Sube y baja Q | PENDIENTE_INTEGRACION | SUBTITULO_PENDIENTE; Título del concurso legible; marcas de podios pendientes. |
| bg515.txp | ¡Felicidades! | PENDIENTE_INTEGRACION | p015 del catálogo; cotejo P14 pendiente. |
| bg621.txp | Variante cromática de bg121; misma señal lejana. | REVISAR_LECTURA | PENDIENTE_LECTURA; Variante cromática de bg121; misma señal lejana. |
| bg801.txp | I ♥ AKUTARE → YO ♥ AXEL | PENDIENTE_INTEGRACION | EDITADO; Variante cromática del cartel de Axel. |
| bg811.txp | Variante cromática de bg311. | CONSERVAR_PROPUESTO | CONSERVAR; Variante cromática de bg311. |
| bg813.txp | Variante cromática de bg313; detalles diminutos. | REVISAR_LECTURA | PENDIENTE_LECTURA; Variante cromática de bg313; detalles diminutos. |
| item.txp | BONUS → BONIF.; SUN → SOL | PENDIENTE_INTEGRACION | Edición histórica; cotejo P14 pendiente.  Aporte manual terminado y registrado; bytes y reinserción aún no acreditados.  Auditoría CLUT 15/12: Banco 2 para BONUS/SUN; banco 0 para iconos. No alterar el aporte manual aprobado.  Archivo manual completo respaldado en rom_hacking/p14_manual/aprobadas, sin cambiar estado de integración. |
| number.txp | 前科 → ANT.; 犯 → DEL.; 賛成 → A / FAVOR; 反対 → EN / CONTRA; NEXT → SIG.; RARITY → RAREZA; POP. → POB.; POW → POD. | PENDIENTE_INTEGRACION | Edición histórica; cotejo P14 pendiente. |
| state2.txp | RARITY → RAREZA; POP. → POB.; COUNTER → CONTRA; COLOR CHAIN → CADENA DE COLOR | PENDIENTE_INTEGRACION | **EDICIÓN GRÁFICA COMPLETA — APROBADA POR EL USUARIO (2026-12-15).** [PNG definitivo](../../../rom_hacking/p14_manual/aprobadas/p006_state2_ES_cadena_corregida.png), 512×256, blob 490a14ad3a42dcfb340dfc034583c1a746138363. Rótulo nativo 309×38 en x202,y218; paleta y demás atributos conservados. [Historial, método y aprobación](../../../rom_hacking/v94_rc13d_layout/state2_color_chain_native/CADENA_CORREGIDA_USUARIO.md). V1–V5 supersedidas. No volver a editar sin autorización. Pendiente exclusivamente remapeo UV, índices TXP/CLUT, reinserción acumulativa y QA PPSSPP. |
| sys2.txp | スキップ → OMITIR | PENDIENTE_INTEGRACION | Edición histórica; cotejo P14 pendiente.  Aporte manual terminado y registrado; bytes y reinserción aún no acreditados.  Archivo manual completo respaldado en rom_hacking/p14_manual/aprobadas, sin cambiar estado de integración. |
| sys5.txp | ATTACKS → ATAQUES; TOTAL COMBO → COMBO TOTAL; DAMAGE → DAÑO; turn → turno | BINARIO_AISLADO_OK | p004; edición del usuario revisada, 16 colores, números/dm conservados, LZS mismo tamaño, 29 miembros intactos, 4895 diferencias ISO por streaming. [Delta y QA](../../../rom_hacking/v94_rc13d_layout/sys5_native_review/README.md). Acumulativo y PPSSPP pendientes.  Aporte manual terminado; hash del PNG registrado en la otra rama difiere del PNG de entrada de la revisión binaria: no se acredita identidad de ambos archivos. Preservar ambas referencias.  Archivo manual completo respaldado en rom_hacking/p14_manual/aprobadas, sin cambiar estado de integración. |
| tcg0003.txp | Trazos muy tenues en pergamino, sin caracteres inequívocos. | REVISAR_LECTURA | PENDIENTE_CLASIFICACION; Trazos muy tenues en pergamino, sin caracteres inequívocos. |
| tcg0007.txp | …… → …… | CONSERVAR_PROPUESTO | CONSERVAR; Bocadillo con puntos suspensivos verticales, sin palabras. |
| wbg11.txp | Logotipo oficial, no requiere sustitución según instrucciones. | CONSERVAR_PROPUESTO | CONSERVAR; Logotipo oficial, no requiere sustitución según instrucciones. |

## 4. Cobertura pendiente de inventariar

| Grupo | Próxima acción | Estado |
|---|---|---|
| Catálogo original ZIP/INDICE.tsv | 80/80 identificadores cotejados con INDICE.tsv; seguimiento de páginas y nombres | Conciliado |
| ANM | Confirmar paletas/fotogramas, 849 atlas JP únicos, localizar todas las copias | Pendiente |
| START_VM / START_VM2 | 105 y 204 planos por edición; cotejar texto y referencias | Pendiente |
| Mapas | Extraer y revisar los 287 mapas; inventariar solo recursos lingüísticos | Pendiente |
| DLC | 18 EDAT, cinco variantes; cotejar gráficos DLC01–03, OMITIR, indicadores y claqueta | Pendiente |
| PARAM.PBP | Icono DATOS ADICIONALES y título SFO; original conservado por motor P14 | Pendiente |
| ISO acumulativa P14/P15 | Recuperar binarios, cotejar SHA y aplicar capas de atlas 22, 142, 37, 23, 38, 394, 476 y 510, y revisar preimagen de sys5.txp en staging; PPSSPP | Bloqueado por falta de binarios y error SDL/PulseAudio |

## 5. Historial de avance

| Fecha | Recurso | Resultado | Commit / evidencia |
|---|---|---|---|
| 2026-12-14 | 20 rangos de P14 | Integración acreditada documentalmente | [Auditoría de hashes](../../../audits/RC13D_P14_INVENTARIO_GRAFICO_HASHES.md) |
| 2026-12-14 | Catálogo JP/EN/ES | 80 fichas, exportación de 160 PNG nativos | [Catálogo](../../../audits/RC13D_P14_CATALOGO_VISUAL_JP_EN_ES.md), [Exportación](../../../audits/RC13D_P14_EXPORTACION_PNG_JP_EN.md) |
| 2026-12-14 | Atlas 22 | BINARIO_AISLADO_OK; no integrado en P14 | [overlay.json](../../../rom_hacking/v94_rc13d_layout/atlas22_native/overlay.json), [QA y método](../../../rom_hacking/v94_rc13d_layout/atlas22_native/README.md), commit b8098c49ba1a8d7f259247096f29c0ee98de0eb3 |

| 2026-12-14 | Atlas 142 | BINARIO_AISLADO_OK; prueba conjunta 22+142 sin cambios externos; no integrado en P14 | [overlay.json](../../../rom_hacking/v94_rc13d_layout/atlas142_native/overlay.json), [QA](../../../rom_hacking/v94_rc13d_layout/atlas142_native/README.md), commit 1a0826c74853b11cbd4f24ef6ce27213ee8e6319 |

| 2026-12-14 | Atlas 37 | BINARIO_AISLADO_OK; edición del usuario EN VIVO, 4/4 planos, 3928 bytes, prueba conjunta 22+142+37 | [overlay.json](../../../rom_hacking/v94_rc13d_layout/atlas37_native/overlay.json), [QA](../../../rom_hacking/v94_rc13d_layout/atlas37_native/README.md), commit 8148b55490fc76b695ec34906ba70cbbcf41f4e4 |

| 2026-12-14 | Atlas 23, 38, 394, 476 y 510 | BINARIO_AISLADO_OK, 18/18 planos, 38877 bytes; reutilización oficial US; prueba conjunta de ocho atlas | [overlay y QA](../../../rom_hacking/v94_rc13d_layout/tv_presenters_native/README.md) |
| 2026-12-14 | Revisión 80 fichas JP/EN | 5 reutilizados, 3 editados previamente, 3 conservación lingüística, 7 sin intervenir por incertidumbre, 4 transcripción, 58 traducción pendiente | [Clasificación completa](../../../audits/RC13D_CLASIFICACION_REUTILIZACION_GRAFICA.md) |

| 2026-12-14 | sys5.txp (p004) | BINARIO_AISLADO_OK; revisión nativa de aporte del usuario, LZS de tamaño idéntico y SHA de flujo ISO verificado; sin prueba conjunta | [Delta, código y QA](../../../rom_hacking/v94_rc13d_layout/sys5_native_review/README.md) |

| 2026-12-14 | Cinco aportes manuales | Conciliación editorial 4/5; estados binarios sin cambios | [Registro original](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/1245fb89ab05452e9b6a6890c1af1cacf86306c2/rom_hacking/p14_manual/REGISTRO_20261214.md) |

## 6. Correspondencia con las páginas del catálogo original

Verificada contra INDICE.tsv del ZIP original. Cada ficha tiene un PNG JP y otro EN. No equivale a integración.

| Página | Identificador |
|---:|---|
| 3 | sys2.txp |
| 4 | sys5.txp |
| 5 | number.txp |
| 6 | state2.txp |
| 7 | item.txp |
| 8 | bg001.txp |
| 9 | bg301.txp |
| 10 | bg801.txp |
| 11 | bg302.txp |
| 12 | bg307.txp |
| 13 | bg314.txp |
| 14 | bg315.txp |
| 15 | bg515.txp |
| 16 | bg121.txp |
| 17 | bg621.txp |
| 18 | bg312.txp |
| 19 | bg313.txp |
| 20 | bg813.txp |
| 21 | tcg0003.txp |
| 22 | Atlas 22 |
| 23 | Atlas 23 |
| 24 | Atlas 24 |
| 25 | Atlas 37 |
| 26 | Atlas 38 |
| 27 | Atlas 39 |
| 28 | Atlas 88 |
| 29 | Atlas 142 |
| 30 | Atlas 144 |
| 31 | Atlas 171 |
| 32 | Atlas 213 |
| 33 | Atlas 223 |
| 34 | Atlas 235 |
| 35 | Atlas 239 |
| 36 | Atlas 248 |
| 37 | Atlas 297 |
| 38 | Atlas 309 |
| 39 | Atlas 360 |
| 40 | Atlas 385 |
| 41 | Atlas 393 |
| 42 | Atlas 394 |
| 43 | Atlas 469 |
| 44 | Atlas 470 |
| 45 | Atlas 475 |
| 46 | Atlas 476 |
| 47 | Atlas 477 |
| 48 | Atlas 479 |
| 49 | Atlas 507 |
| 50 | Atlas 510 |
| 51 | Atlas 518 |
| 52 | Atlas 523 |
| 53 | Atlas 524 |
| 54 | Atlas 535 |
| 55 | Atlas 536 |
| 56 | Atlas 552 |
| 57 | Atlas 584 |
| 58 | Atlas 739 |
| 59 | Atlas 846 |
| 60 | Atlas 847 |
| 61 | Atlas 313 |
| 62 | Atlas 314 |
| 63 | Atlas 315 |
| 64 | Atlas 316 |
| 65 | Atlas 317 |
| 66 | Atlas 318 |
| 67 | Atlas 319 |
| 68 | Atlas 320 |
| 69 | Atlas 321 |
| 70 | Atlas 322 |
| 71 | Atlas 323 |
| 72 | Atlas 324 |
| 73 | Atlas 325 |
| 74 | Atlas 326 |
| 75 | Atlas 327 |
| 76 | Atlas 328 |
| 77 | Atlas 329 |
| 78 | Atlas 330 |
| 79 | Atlas 331 |
| 80 | Atlas 332 |
| 81 | Atlas 333 |
| 82 | Atlas 334 |

Fuentes de inventario: [ANM07](../../../tools/anm/lote07/CANDIDATOS_ACTUALIZADOS.tsv), [Visual02](visual02/ROTULOS_EDITADOS.tsv), [Visual03](visual03/ROTULOS_EDITADOS.tsv), [Visual04](visual04/FONDOS_REVISION_DETALLE.tsv). No reemplazar este registro por listados separados al hacer futuros avances.


## 7. Conciliación del registro de texturas manuales

Fuente: [registro editorial de la rama p14-texturas-manuales-20261214](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/1245fb89ab05452e9b6a6890c1af1cacf86306c2/rom_hacking/p14_manual/REGISTRO_20261214.md), commit `1245fb89ab05452e9b6a6890c1af1cacf86306c2` (único archivo añadido: REGISTRO_20261214.md). Se registran cuatro texturas terminadas editorialmente y una parcial (4/5, 80% editorial del lote). No se modifican los estados ni totales binarios del maestro. Los hashes siguientes se transcriben del registro, no se han recalculado sobre los adjuntos en esta verificación.

| Archivo aportado | Dimensiones y modo | Bytes | SHA-256 | Estado editorial |
| p003_sys2.png | 256×128 RGBA | 4719 | 90c43d771895cda025fac4163cce0b61f9d58f82de8cb822a386c6996c003474 | Corregido por el usuario |
| p004_sys5.png | 256×128 RGBA | 8816 | bece7a20ef23197bfc4aca1bff078ca079afc2473363ed7072e86e871277b157 | Corregido por el usuario |
| p006_state2.png | 512×256 RGBA | 13017 | dd3f6eb68e890bf25e395fb0d228e69df719ad9c8f4bde3d0f880900e399db53 | Atributos aprobados; COLOR CHAIN pendiente |
| p007_item.png | 256×128 RGBA | 9819 | 9bee9e783227144502eec04fad255cf0c73d2f5448cc1747151d7a643b6eb1d7 | Corregido por el usuario |
| p008_bg001(1).webp | 480×170 RGB | 2858 | 0164344a9a70f54099ddfb51e2af392884d22f6a235a236f3d5ebc256f170c85 | Corregido por el usuario |

**Discrepancia sys5:** el registro editorial fija SHA-256 `bece7a20ef23197bfc4aca1bff078ca079afc2473363ed7072e86e871277b157`, mientras que [overlay.json de sys5_native_review](../../../rom_hacking/v94_rc13d_layout/sys5_native_review/overlay.json) fija como PNG de entrada `ac90dc5947f6f4ba583640c67c4f25db76c3b7a3f555f5ded8a87ef76a04d459`. No se puede afirmar que sean la misma revisión sin cotejar los archivos reales. El delta ya publicado permanece intacto. No se fusiona la rama antigua ni se alteran las cuatro texturas terminadas. Toda edición futura será nativa y respetará los aportes aprobados; para state2 solo completar el texto pendiente tras recuperar CLUT y verificar UV. No hay PNG ni binarios nuevos en esta conciliación.


## 8. Pantalla de advertencia inicial — MOV00.PMF localizado

Captura aportada por el usuario el 2026-12-14: después de NIPPON ICHI SOFTWARE PRESENTA y antes de los menús. No es un TXP independiente: texto incrustado en el vídeo de apertura de ambas ISO PSP, verificado por decodificación de los primeros fotogramas.

| Campo | Resultado |
|---|---|
| Recurso | /PSP_GAME/USRDIR/MOV00.PMF |
| JP | offset 375390208; 15771648 B; SHA-256 e0abe4bb6f8070268dd89eed2a86d2efd171f751db60e936b9731e6a93183752 |
| US | offset 217907200; 15800320 B; SHA-256 b78f0aecdae5486b8798c39a4820528660944edd3931a8e83d4474514f276191 |
| Resolución | 480×272 |
| Texto ES candidato | A los que están ante la pantalla / Jueguen con la habitación iluminada / y más lejos de la pantalla que yo. / ¡Y ahora, a jugar! |
| Estado | PARCIAL_AVISO_ES_VERIFICADO_PPSSPP; V2 aprobada visualmente por el usuario, advertencia reinsertada en PMF de tamaño original y observada en PPSSPP; canción y acumulativo pendientes |
| Tipografía | Glifos US recuperados y caracteres ausentes reconstruidos; no IA generativa |
| Limitaciones | Fondo bajo texto superpuesto restaurado aproximadamente; falta reconstruir PMF con audio, probar sincronización y presupuesto binario, integrar y verificar PPSSPP |

[Código y auditoría de la advertencia](../../../rom_hacking/v94_rc13d_layout/mov00_warning_native/README.md). Los 107 recursos gráficos individualizados mantienen sus estados y cantidades: los vídeos se registran aparte. No se modifica el parcheador acumulativo en esta intervención.

**Revisión V2 (2026-12-14):** márgenes de extracción ampliados, componentes de letras aislados, espaciado y contorno suavizados; texto sin cambios. [Método y hashes V2](../../../rom_hacking/v94_rc13d_layout/mov00_warning_native/REVISION_V2.md). Aprobación visual, PMF/audio e integración pendientes. Se conserva V1; el fondo bajo texto sigue siendo aproximado. No cambia el total de recursos ni estados binarios.

**Reconstrucción PSMF (2026-12-14):** V2 aprobada por el usuario; 177/3300 fotogramas recodificados, los otros 3123 idénticos; 886 paquetes de audio intactos. Aviso visto en PPSSPP 1.20.4 sobre ISO aislada. [Reconstrucción y QA](../../../rom_hacking/v94_rc13d_layout/mov00_warning_native/RECONSTRUCCION_PSMF.md) · [SRT de referencia](../../../rom_hacking/v94_rc13d_layout/mov00_warning_native/advertencia_es.srt). La película no está totalmente traducida; falta transcribir/sincronizar la canción y comprobar otros textos. No se incorpora al P14/P15 hasta validar el acumulativo.

## 9. Registro audiovisual PMF

[Inventario maestro PMF](REGISTRO_MAESTRO_PMF.tsv): nueve archivos en la ISO JP, verificados por directorio ISO9660 y hashes. 0 totalmente traducidos, 1 parcialmente localizado (MOV00), 8 sin traducir. Separado de los 107 recursos gráficos individualizados. La advertencia MOV00 es la única intervención audiovisual de esta tanda.

**MOV00 — fuentes y prueba SRT:** se identificó oficialmente 罪な薔薇 y se localizaron referencias subtituladas ES/EN y Steam. El script nuevo incorpora subtítulos SRT en GOP de PSMF con presupuesto exacto por AU; prueba con el título Rosa pecadora, 55 fotogramas con texto y 57 recodificados, 3243 restantes idénticos, audio y advertencia intactos. [Fuentes y QA](../../../rom_hacking/v94_rc13d_layout/mov00_warning_native/FUENTES_Y_PRUEBA_SUBTITULOS.md). No sustituye el PMF aprobado. Pendiente letra aportada/autorizada, sincronización exacta, QA completa y PPSSPP. Inventario PMF: 0 completos, 1 parcial, 8 sin traducir.

**MOV00 — letra aportada y extracción de audio:** 34/34 líneas de las capturas de PetitLyrics traducidas JP→ES, con variantes L05/L27/L32 documentadas; 2374 bloques ATRAC3plus extraídos y decodificados, referencia privada MP4 de 110.110 s alineada según PTS. [Letra JP/ES](../../../rom_hacking/v94_rc13d_layout/mov00_warning_native/MOV00_Rosa_pecadora_JP_ES.tsv) · [QA y límites](../../../rom_hacking/v94_rc13d_layout/mov00_warning_native/LETRA_Y_AUDIO_QA.md). El TSV no tiene tiempos verificados; falta seleccionar los versos cantados en el montaje PSP, sincronizar, subtitular e integrar. Se conserva MOV00_ES.pmf aprobado sin cambios. Inventario PMF: 0 completos, 1 parcial, 8 sin traducir.

**MOV00 — preparación de sincronización:** PCM medido: música aprox. 16.8–107 s, sin atribuir tiempos a versos. Editor HTML y validador de marcas SRT; 1 prueba válida y 6 rechazos comprobados en validador. Node verifica sintaxis del editor; prueba de navegador bloqueada por política file://. Comparación JP/US a 28 s confirma variante del logotipo oficial, conservado por ahora. [QA y método](../../../rom_hacking/v94_rc13d_layout/mov00_warning_native/SINCRONIZACION_QA.md). No se modificó el PMF; 0 intervalos vocales acreditados. Inventario PMF: 0 completos, 1 parcial, 8 sin traducir.

**MOV00 — sincronización de referencia PS2 (2026-12-15):** ASS de Karaoke Mugen localizado y leído; 9 eventos con marcas silábicas, convertidos a 11 subtítulos ES (L01–L11) entre 34.870 y 95.310 s. 23 líneas restantes no figuran en ASS. Previa MP4 con subtítulos seleccionables, 3300/3300 paquetes vídeo y 4744/4744 audio idénticos a la referencia privada. [Fuente, SRT y QA](../../../rom_hacking/v94_rc13d_layout/mov00_warning_native/SINCRONIZACION_REFERENCIA_PS2.md). El desfase y las omisiones en PSP aún no se han acreditado por escucha/comparación; no se alteró el PMF aprobado ni el acumulativo. Inventario PMF: 0 completos, 1 parcial, 8 sin traducir.

## 10. Auditoría de paletas nativas (2026-12-15)

[Informe de revisión CLUT](../../../audits/RC13D_P14_AUDITORIA_CLUT_20261215.md). 80 fichas JP/US, 160/160 hashes de recursos y PNG verificados contra las dos ISO y catálogo; 1276 ocurrencias de bancos; 647 variantes visibles exportadas. 18 referencias con CLUT alternativa recomendada, 13 con variantes a preservar, 49 sin defecto de paleta identificado. state2.txp: tabla 0 banco 6 para COLOR CHAIN y cifras, banco 0 para atributos. item.txp: banco 2 para BONUS/SUN. Atlas 523: tabla 2. Las referencias recomendadas no prueban el banco efectivo en todas las escenas. No se modificaron ISO, CLUT, planos ni aportes aprobados. Se conserva la clasificación binaria de los 107 recursos. ZIP local Disgaea2_P14_Paletas_Nativas_Revisadas.zip, SHA-256 69a02ca8130f7bd7631b75aa62c8e40af1a973ede9490c6b60734975667bbd1d.

**state2 — edición localizada (2026-12-15):** región CADENA DE COLOR de 256×38 preparada, 15 colores del banco 6, sin cambios fuera de la zona en referencia original. [Datos y receta](../../../rom_hacking/v94_rc13d_layout/state2_color_chain_native/README.md). PNG manual del usuario no recuperado; no se cuenta como terminado ni integrado. Totales sin cambios.

**Respaldo manual y state2 multicolor (2026-12-15):** cinco PNG/WebP manuales copiados por blob exacto desde la rama manual (commit 8b500b4fdbc4127ce230ae07087921f3c7fdf84b), [archivos](../../../rom_hacking/p14_manual/). La candidata `p006_state2_ES_multicolor.png` se creó sobre el PNG manual exacto, solo región inferior derecha, colores originales de banco 0 recuperados mediante correspondencia con banco 6; 8819 píxeles internos distintos y cero componentes externos distintos. [Revisión multicolor](../../../rom_hacking/v94_rc13d_layout/state2_color_chain_native/REVISION_MULTICOLOR.md). Se descarta la imagen IA anterior. Estado editorial candidato; aprobación, índices TXP, reinserción y PPSSPP pendientes. Totales binarios sin cambios.

**state2 V2 multicolor pulida:** [informe](../../../rom_hacking/v94_rc13d_layout/state2_color_chain_native/REVISION_MULTICOLOR_V2.md) y [PNG](../../../rom_hacking/p14_manual/pendiente/p006_state2_ES_multicolor_v2.png). 6337 píxeles modificados exclusivamente dentro del rótulo, cero cambios fuera; original y V1 conservados. Guía comparativa de edición nativa, sin generación IA. Pendiente aprobación, reinserción y QA PPSSPP; totales binarios sin cambios.


**state2 V3:** [informe](../../../rom_hacking/v94_rc13d_layout/state2_color_chain_native/REVISION_MULTICOLOR_V3.md). D reparada, COLOR recortado íntegramente del original, 6273 píxeles distintos solo dentro del rótulo. CADENA DE compactado en la primera celda, COLOR en segunda; validar disposición en PPSSPP. Sin integración ni cambios en totales.


**state2 V4:** [informe](../../../rom_hacking/v94_rc13d_layout/state2_color_chain_native/REVISION_MULTICOLOR_V4.md). Glifos recortados con bordes originales; COLOR íntegro; guía de anchura nativa y candidata ajustada. Cero cambios externos; sin integración ni cambios en totales.


**state2 V5:** [informe](../../../rom_hacking/v94_rc13d_layout/state2_color_chain_native/REVISION_MULTICOLOR_V5.md). Pata izquierda de A restaurada en ambas ocurrencias. Guía nativa sin compresión, variante ajustada 512×256 verificada con cero cambios fuera del rótulo. Pendiente solución UV/espacio para conservar proporciones nativas en juego; sin cambios de estado binario.


**state2 — cadena corregida por el usuario:** [PNG completo](../../../rom_hacking/p14_manual/aprobadas/p006_state2_ES_cadena_corregida.png) y [QA](../../../rom_hacking/v94_rc13d_layout/state2_color_chain_native/CADENA_CORREGIDA_USUARIO.md). Copia exacta del aporte de main en rama acumulativa. Rótulo nativo 309×38 situado en x202,y218 sin estrechar letras ni cubrir otros gráficos; cero cambios externos a la zona de edición. Pendiente remapeo UV, reinserción y QA PPSSPP. No modifica estados ni totales de integración binaria.


**Cierre editorial de state2.txp (2026-12-15):** usuario aprueba expresamente el PNG final con CADENA DE COLOR. Traducción y edición gráfica completas; archivo definitivo respaldado. No requiere nuevas correcciones gráficas. Estado binario permanece PENDIENTE_INTEGRACION, sin aumentar el recuento de recursos integrados.


**Respaldo PNG de recursos sin nueva edición (2026-12-15):** [carpeta y manifiesto](../../../rom_hacking/p14_manual/recursos_sin_edicion/README.md). Ocho PNG completos de fuente EN, verificados byte por byte: cinco placas de presentadores y tres referencias de conservación (325/326/739), con igualdad RGBA JP/EN comprobada en los tres últimos. Los otros siete candidatos de conservación aún no están verificados ni exportados. No cambian estados de reinserción ni totales binarios.
