# RC13D-P14 — inventario gráfico documental por hashes (2026-12-14)

Referencia inmutable: a7a32c80da901727be925d246a467249341f2926. Rama de desarrollo rc12u-espaciado-nativo. ISO JP original 854360064 bytes, SHA-256 `afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55`. ISO P14 esperada 862767104 bytes, SHA-256 `ab782b4acfaf7070f088848fe0f379c0238de2b7741cb2eaa22a0b1989904813`.

Alcance: auditoría de fuentes, manifiestos y QA publicados; no se dispuso de los bytes de una ISO P14 ni de su EXE/ZIP para extraer y recalcular hashes. P14 QA acredita igualdad fuera de EBOOT frente a P13; engine.go instala fuente, 19 rangos de capítulos/FIN/prólogo aprobado y atlas RC12P antes de capas de sistema. RC12P recuperación acredita ejecución de las 20 reinserciones y relectura de hashes. No declarar comparación nueva de ISO ni certificación visual. SHA distinto no prueba traducción, SHA original no implica texto por traducir. No computar porcentaje global.

## 1. Integración acreditada por cadena acumulativa

SHA-256 de preimagen original y destino esperado, no medición nueva de P14. Para name.txp se sustituye el registro provisional por RC12P; para prólogo se sustituye por RC12F aprobado. No se suman identificadores internos a recursos físicos.

| Recurso | Contenido | Offset ISO | Bytes | SHA-256 JP | SHA-256 esperado |
| --- | --- | --- | --- | --- | --- |
| anm7101.dat/block1/plane0 | Prólogo RC12F | 610682240 | 131072 | 4d5f2a5d10fd12b0421be45dafd790498882f602e008f06df3eb00d016c26dad | b42fcd5829a0f24c9e4143a22cf490d41a1ad746fd3b7cf73eeeff128d086d36 |
| anm8448.dat/block5/plane0 | FIN | 591402480 | 8192 | 2f9298e048eaaa77930ef2c3ec7cc032bb6ebbfb2abe6b760ece7ff1f2b2b7d6 | 7c5d02fd645fc5e3305ce7e37be24bae0f0b8c2b2bbfda2b31b7aa96bc91d6d0 |
| bg110.txp | La hija única del rey demonio | 525230080 | 82640 | 2767b0b9aa4a3767d0cb392442aabfae3982676fd41222f3651cce9a4b7c7b8e | 93405d9274b6a03ce430aa099075ea6f0cb170032f1dd259d3b3ab19a7118b04 |
| bg120.txp | Rozalin, la mentirosa | 520198144 | 82640 | 7c7d923df3651f9eb3ccf53bb3ad9f0df4315a125cdbda3874dceb1621955b81 | 7e79b8765ef3aa3145c74b0548ad6242380a79cf8f16c285498e8d7006320a79 |
| bg130.txp | Desciende la deidad demoníaca | 521609216 | 82640 | 5d9029f48fde8a129760b803198f42dda18a2318521627e29abce967ff92cdd3 | 33b879b1e9f9a5029d812b137098d2a9c3a2cce757f08331d202af0008e95724 |
| bg140.txp | El plan secreto de Axel | 528281600 | 82640 | 12227804f52450fe26834b6230a98aea218c2755a3f8d1a6e1390fb671ffe91e | f7b4f51aaac460659086a51560c4639242c58e6ee282490a8ba1c05e2a22991c |
| bg150.txp | Una promesa torpe | 531957760 | 82640 | ceb39c0b6971d2e5c50b15f60787630804b3a9a0aca411c633eee5ea63b23b4a | efd5813fd2e89661b554fd4a55937ce1bc7526118ee6b028267d8ff7f29739be |
| bg160.txp | El coliseo | 531017728 | 82640 | 3a951ec5945aa7b6463c947ec6f6ad605d1b033eaa04607b97602109d7702b02 | aafb8f4341c1cef70c4447cf5bcf2e24e9fe30192a43f5d7c20a4f82a077f0e4 |
| bg170.txp | El torneo de las dudas | 527091712 | 82640 | e56600aed619baa19d1a70dcae2cc6cff5b2b4215b107e1862a3638b9d16164e | 4155632e67b473828bdac4ae6469eae880ecf4e42d3910e4c477dc4735940502 |
| bg180.txp | ¡¡Aparece el rey demonio Zenon!! | 524496896 | 82640 | a467dade463cfb6a29f021b0be8999f937b18c6599d2f34e927dfd3a89b64cb1 | fba0248ebc0cf6124b1fed7f6bb81ebdca8736660bab22258f10d1bca3202ede |
| bg190.txp | Invocación del rey demonio | 524902400 | 82640 | 0986501cdb49c36c3d91c2e374bf6803349640b218f8778a4a99f67d81e89c74 | da4e40de550efb444cdea7bc61f002118fff2b4066057a572d89aec8c5ee6f45 |
| bg200.txp | Dos ninjas | 529289216 | 82640 | 14a7a8f7129ea3eb5151fc494bc56f11e45b2d2426782830556dad79b267f79a | 8cbe028ad2e92ccd047d6c131dadbd2313aadd5ebbc20961dc93e161d70ca30b |
| bg210.txp | El despertar | 527937536 | 82640 | 6b707097c3091a14664a49b268cbfcc0b4d5e95b2e6b774cc324e77d4430c2dc | 57a7d296a4bab97d39641f738310fd5f272ac2c7771ed3ff89035c05cf96b583 |
| bg220.txp | La toma del castillo de Zenon | 520114176 | 82640 | db0d4cbcd26b3112dd9bfdcf5710cbe16362d7f8ad042f1945e105cc21a814d4 | d929733d886dbc4479edb4b361b0a6885a5189db4ed8636538a6cdfb72f949c9 |
| bg230.txp | La verdad | 523915264 | 82640 | 2e5747629922f3a9dc24fd742458e44dd6ae96ef97af07acca3dfd0b171028ef | 043fa507d47cf88cc6a610a7ef6b3c0a802bb828f58b3da67979738d935a55c9 |
| bg810.txp | Escuadrón Maligno Akuranger | 529602560 | 82640 | 661c72e4f7802c2f3b12094dd27227631794b7b04cb4bf0226e019cdcaf57755 | 4ef7306786515cf50fbd32f9b33ce38d576f0642e193cfce16832e6f894b1c4b |
| bg820.txp | Makai Wars | 529373184 | 82640 | 961a2ee55e6d401ae97dc0355d056238e6b71ed1b24ac91ee3a3d308967f1fe1 | 1b0c04d326cfd326fee7afceb25f4ba13592f085055b2293cd6d3b60e1bfc359 |
| bg830.txp | Espectáculo con cena | 528433152 | 82640 | 72a7f574cccb514f8fb55ec768f04cdda0f7b080a06d6e27d9ab66dac0c0466b | d546ee8212880357be34749714b9b88f47a2a3f477d5d2601d69174499710054 |
| bg840.txp | ¡Héroe oscuro! | 529999872 | 82640 | 899153aab01e21d0c765de56b4bb8d6a1e3730bd1f96540c50085071124c6ad2 | e1ae5e8792b21e2ef186bc4dcf0a234298c6370b37301ca40d30b67be56eff8e |
| name.txp | 22 IDs de interlocutores | 520048640 | 32848 | ff90b02a0ee46615a3711318e09f59164c52c1b81faf1b9c6f0451b192d1344c | e6d75cafd2c788c439b30fe1c0b930d7760adc820720eac6336f885053f50026 |

Atlas de nombres: 1: ????; 2: Adell; 3: Rozy; 4: Rozalin; 5: Hanako; 6: Taro; 7: Mamá; 8: Papá; 9: Axel; 10: Directora; 11: Etna; 12: Laharl; 13: Flonne; 14: Escuadrón Prinny; 15: Tink; 16: Fubuki; 17: Yukimaru; 18: Hombre enmascarado; 19: Mujer enmascarada; 20: Rey demonio Zenon; 21: Rey demonio Zenon; 22: Tiburón. FontB0001.txp, fontB.fnt, fontB.ftd: fuente separada, aplicada por motor; no usar hash antiguo de START como hash de fuente P14. PPSSPP histórico: prólogo y primeros rótulos Adell/Mamá; 17 carátulas y FIN no certificadas todas en escena.

## 2. Edición histórica, no acreditada individualmente en P14

Los siguientes rótulos de Visual02/03 constan editados en versiones aisladas. Se requiere cotejar cada textura/plano contra P14; no se presume que permanezcan traducidos ni que estén necesariamente originales.

| Recurso | Original | Español | Estado P14 |
| --- | --- | --- | --- |
| sys2.txp | スキップ | OMITIR | Sin verificación individual |
| sys5.txp | ATTACKS | ATAQUES | Sin verificación individual |
| sys5.txp | TOTAL COMBO | COMBO TOTAL | Sin verificación individual |
| sys5.txp | DAMAGE | DAÑO | Sin verificación individual |
| sys5.txp | turn | turno | Sin verificación individual |
| number.txp | 前科 | ANT. | Sin verificación individual |
| number.txp | 犯 | DEL. | Sin verificación individual |
| number.txp | 賛成 | A / FAVOR | Sin verificación individual |
| number.txp | 反対 | EN / CONTRA | Sin verificación individual |
| number.txp | NEXT | SIG. | Sin verificación individual |
| number.txp | RARITY | RAREZA | Sin verificación individual |
| number.txp | POP. | POB. | Sin verificación individual |
| number.txp | POW | POD. | Sin verificación individual |
| state2.txp | RARITY | RAREZA | Sin verificación individual |
| state2.txp | POP. | POB. | Sin verificación individual |
| state2.txp | COUNTER | CONTRA | Sin verificación individual |
| bg001.txp | PRESENTS | PRESENTA | Sin verificación individual |
| item.txp | BONUS | BONIF. | Sin verificación individual |
| item.txp | SUN | SOL | Sin verificación individual |

## 3. Fondos y subtítulos

| Recurso | Estado histórico | Observación | JP/original | ES | Estado P14 |
| --- | --- | --- | --- | --- | --- |
| bg121.txp | PENDIENTE_LECTURA | Señal distante; no se distingue texto inequívoco. |  |  | Sin verificación individual |
| bg301.txp | EDITADO | Cartel de admiradores; se conserva el corazón. | I ♥ AKUTARE | YO ♥ AXEL | Sin verificación individual |
| bg302.txp | SUBTITULO_PENDIENTE | Cinco anotaciones con flechas; conservar composición. | なぞの模様 / 怖い顔 / 強い腕（一億馬力） / ヘタレ / 逃げ惑う人たち | Símbolo misterioso / Rostro aterrador / Brazo poderoso (100 millones de caballos de fuerza) / Cobarde / Gente que huye despavorida | Sin verificación individual |
| bg307.txp | EDITADO | Mensaje de espera; restauración local y banda de contraste. | そのまましばらくお待ちください | Por favor, permanezcan a la espera. | Sin verificación individual |
| bg311.txp | CONSERVAR | Flechas y señales iconográficas; sin texto identificable. |  |  | Sin verificación individual |
| bg312.txp | PENDIENTE_LECTURA | Carteles escolares: trazos japoneses visibles; lectura íntegra no certificada. |  |  | Sin verificación individual |
| bg313.txp | PENDIENTE_LECTURA | Ilustración con detalles diminutos; no se identifica texto inequívoco. |  |  | Sin verificación individual |
| bg314.txp | SUBTITULO_PROVISIONAL | Nota manuscrita: lectura compatible, no certificada. | カ、カメラだ | ¡U-una cámara! | Sin verificación individual |
| bg315.txp | SUBTITULO_PENDIENTE | Título del concurso legible; marcas de podios pendientes. | おさいふいっぱいクイズ アップダウンQ | Concurso del bolsillo lleno: Sube y baja Q | Sin verificación individual |
| bg621.txp | PENDIENTE_LECTURA | Variante cromática de bg121; misma señal lejana. |  |  | Sin verificación individual |
| bg801.txp | EDITADO | Variante cromática del cartel de Axel. | I ♥ AKUTARE | YO ♥ AXEL | Sin verificación individual |
| bg811.txp | CONSERVAR | Variante cromática de bg311. |  |  | Sin verificación individual |
| bg813.txp | PENDIENTE_LECTURA | Variante cromática de bg313; detalles diminutos. |  |  | Sin verificación individual |
| tcg0003.txp | PENDIENTE_CLASIFICACION | Trazos muy tenues en pergamino, sin caracteres inequívocos. |  |  | Sin verificación individual |
| tcg0007.txp | CONSERVAR | Bocadillo con puntos suspensivos verticales, sin palabras. | …… | …… | Sin verificación individual |
| wbg11.txp | CONSERVAR | Logotipo oficial, no requiere sustitución según instrucciones. | Sin verificación individual |

## 4. ANM: candidatos históricos

58 rangos históricos ANM03–07 + FontB + OMITIR; no son 58 texturas ni se acreditan íntegramente por el instalador P14. FIN y prólogo sí tienen reemplazo explícito actual. 66 planos de créditos en tres copias; delta original Visual01 no recuperado. 849 planos únicos cribados, 4396 imágenes RGBA candidatas, 2808 excepciones de referencias; no equivale a texto pendiente por unidad. 287 mapas requieren extracción/revisión.

| Atlas | Lectura | Ocurrencias | Estado histórico | Nota | Estado P14 |
| --- | --- | --- | --- | --- | --- |
| 23 | ウサギ / プレネール; nombres del noticiero | 8 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 24 | ニュース速報 / 武闘会、優勝者が決定！！ | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 25 | Satelai TV; logo | 14 | CONSERVACION_PROPUESTA_MARCA | Logotipo Satelai TV; marca no traducida, uso no certificado | Cotejo pendiente / conservar si no lingüístico |
| 37 | LIVE | 4 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 38 | ウサギ / プレネール; nombres del noticiero | 5 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 39 | ニュース速報 / お手柄ヒーロー登場！ | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 88 | 有罪 | 2 | EDITADO_NATIVO_PROVISIONAL_COMPOSICION |  | Cotejo pendiente / conservar si no lingüístico |
| 144 | ニュース速報 / 伝説の魔王ゼノンが実在 / 環境破壊 | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 146 | Alfabeto latino; glifos | 2 | CONSERVACION_PROPUESTA_GLIFOS | Alfabeto latino aislado; no palabras | Cotejo pendiente / conservar si no lingüístico |
| 171 | ニュース速報 / 話題の超大作、またしても頓挫 | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 213 | 難易度 / estrella | 2 | EDITADO_PROVISIONAL_COMPOSICION | DIFI/CUL/TAD; 2 copias; estrella preservada | Cotejo pendiente / conservar si no lingüístico |
| 223 | 力が欲しいか; tres líneas | 3 | EDITADO_NATIVO_ISO_AISLADA |  | Cotejo pendiente / conservar si no lingüístico |
| 238 | 終劇 | 1 | EDITADO_NATIVO_PROVISIONAL_COMPOSICION |  | Recurso equivalente integrado (ver sección 1) |
| 239 | 今週のピックアップ / cartel cinematográfico fragmentado | 1 | EDITADO_NATIVO_ISO_ANM07 | Cabecera y titular editados; fondo restaurado localmente | Cotejo pendiente / conservar si no lingüístico |
| 248 | 仮; marcas en panel | 1 | EDITADO_NATIVO_ISO_ANM07 | ANM07 texto editado | Cotejo pendiente / conservar si no lingüístico |
| 297 | FIRE! / LOCK ON / marcas | 1 | EDITADO_NATIVO_ISO_ANM07 | ANM06 combate | Cotejo pendiente / conservar si no lingüístico |
| 309 | ダロス大河 / LIVE | 2 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 313 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 314 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 315 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 316 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 317 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 318 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 319 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 320 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 321 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 322 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 323 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 324 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 325 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 326 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 327 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 328 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 329 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 330 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 331 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 332 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 333 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 334 | Créditos, duplicados de anm8312.dat; Visual 01 heredado | 3 | HEREDADO_DUPLICADO_BINARIO_CONFIRMADO | 3 copias exactas en fuente; delta previo no disponible | Cotejo pendiente / conservar si no lingüístico |
| 360 | 緊急速報 / 魔王ゼノン倒される！！ | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 385 | Claqueta PLASMA HEART; compartida START | 2 | PARCIAL_CLAQUETA_EDITADA | Campos editados en dos copias base y 18 DLC; firma conservada; lectura de campos ocultos no certificada | Cotejo pendiente / conservar si no lingüístico |
| 388 | Prólogo gráfico japonés, 11 líneas | 1 | EDITADO_NATIVO_ISO_AISLADA |  | Recurso equivalente integrado (ver sección 1) |
| 393 | ニュース速報 / 魔王ゼノン復活！ | 2 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 394 | アクターレ / プレネール | 3 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 470 | 今週のピックアップ / ヴェルダイムが、いま一番熱い！！ | 1 | EDITADO_NATIVO_ISO_ANM07 | Cabecera y titular editados; fondo restaurado localmente | Cotejo pendiente / conservar si no lingüístico |
| 475 | Congratulations! | 1 | EDITADO_NATIVO_ISO_ANM07 | ANM07 texto editado | Cotejo pendiente / conservar si no lingüístico |
| 476 | プレネール | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 477 | ニュース速報 / 裏マップ完全制覇！！ | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 479 | ニュース速報 / ヴェルダイムで武闘会開催！ | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 507 | ニュース速報 / 食品偽装疑惑、明るみに | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 510 | アクターレ / プレネール | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 518 | 決可否 / 賛成 / 反対 / 暗黒議会 | 1 | PROVISIONAL_COMPOSICION_ANM06 | Votos, placa, APROB/RECHAZ+ADO; composición sin certificación | Cotejo pendiente / conservar si no lingüístico |
| 519 | Símbolos y Z de sueño | 1 | CONSERVACION_PROPUESTA_SIMBOLOS | Iconos y Z de sueño, sin texto inequívoco | Cotejo pendiente / conservar si no lingüístico |
| 524 | ニュース速報 / 元・ダークヒーロー殺害される！ / 最近の子供たちの一般常識 | 1 | EDITADO_NATIVO_ISO_ANM03_04 |  | Cotejo pendiente / conservar si no lingüístico |
| 535 | Carta Hanako página 1 | 1 | EDITADO_NATIVO_ISO_AISLADA |  | Cotejo pendiente / conservar si no lingüístico |
| 536 | Carta Hanako página 2 | 1 | EDITADO_NATIVO_ISO_AISLADA |  | Cotejo pendiente / conservar si no lingüístico |
| 552 | Trazos manuscritos amarillos; lectura incierta | 1 | CANDIDATO_REVISION_DETALLE |  | Cotejo pendiente / conservar si no lingüístico |
| 584 | Doce nombres geográficos | 1 | EDITADO_NATIVO_ISO_AISLADA |  | Cotejo pendiente / conservar si no lingüístico |
| 739 | Marcador rojo NO; lectura parcial | 1 | CANDIDATO_REVISION_DETALLE |  | Cotejo pendiente / conservar si no lingüístico |
| 846 | LevelUp / CHECK! / HELP? / NO DATA; edición previa parcial | 1 | PARCIAL_START_REINSERTADO | NIVEL ↑, ¡MIRA!, ¿AYUDA? integrados base y 18 DLC; NO DATA rect1 tiene 1 referencia; clasificación pendiente | Cotejo pendiente / conservar si no lingüístico |
| 847 | Marcas junto a cofres; lectura incierta | 1 | CANDIDATO_REVISION_DETALLE | Cotejo pendiente / conservar si no lingüístico |

## 5. DLC

18 EDAT, cinco variantes. P14 QA acredita hashes globales iguales a P07; falta cotejo de miembros gráficos DLC01–03 (OMITIR, NIVEL ↑, ¡MIRA!, ¿AYUDA? y claqueta). PARAM.PBP original esperado `84f9786496dd920b45c68d8b09be96bfaa4886a768193ee38e6272319dbf60d6`; versión histórica traducida `61a06c67d5dbab591a78269972e60e940a173566fa580b99dbd06a63088efce1`. El motor conserva PARAM.PBP y el manifiesto original fija el primero: no se acredita instalación del icono DATOS ADICIONALES ni título SFO español. Retratos y cut-ins sin texto identificado: conservar, no contarlos como pendientes de traducción.

## 6. PMF

Nueve vídeos inventariados, no se acredita reinserción de subtítulos en P14. Hashes son del original, no lecturas P14. Priorizar MOV00/MOV01; publicidad MOV02–07 y logotipos requieren decisión editorial; no traducir marcas por defecto.

| Recurso | SHA-256 original | Clasificación | Observación |
| --- | --- | --- | --- |
| /PSP_GAME/ICON1.PMF | 53ac001d42a38d965264ac3473e3b195b19ed2cbb422ed7a3c5a43bfeccf95cd | icono animado | Adell y Rozalin en montaje de acción; libro y logotipo Disgaea 2 Portable al final. |
| /PSP_GAME/USRDIR/MOV00.PMF | e0abe4bb6f8070268dd89eed2a86d2efd171f751db60e936b9731e6a93183752 | animación Disgaea 2 | Libro con título DISGAEA 2, luna, paisaje, personajes y secuencias de combate; candidato a apertura; condición de reproducción no comprobada. |
| /PSP_GAME/USRDIR/MOV01.PMF | a1b2c9829260215e2deac0fc95f320238ff5130dc74c036699fd3a9fe66ae16e | escena animada Disgaea | Personajes de la saga, tipografía de impacto de manga, rayos y figuras inmóviles al final. Evento concreto pendiente. |
| /PSP_GAME/USRDIR/MOV02.PMF | 6458ddbd3761ba8d90f4803d85db358b55b7713a643273e8c79ac1f435d2f974 | anuncio de Infinite Loop | Logo インフィニットループ 古城が見せた夢; capturas PSP y presentación del sistema de posesión; 好評発売中, ya a la venta. |
| /PSP_GAME/USRDIR/MOV03.PMF | c3edf29e940c1b3a1728631c2936ca3715d368d542736b6b25c8874587b8f2e6 | anuncio de Prinny | Logo プリニー ～オレが主人公でイイんスか？～, juego de protagonismo, noticias demoníacas, postre, GAME OVER y promoción de venta. |
| /PSP_GAME/USRDIR/MOV04.PMF | 51b016f16061d1b84aa53eed548c078fee1fb73b45fd63fb41b1e72321683be3 | anuncio de Musō Tōrō | Logo 夢想灯籠; faroles, figuras, texto sobre oni y humanos, 伝奇アドベンチャー (aventura de leyenda sobrenatural). |
| /PSP_GAME/USRDIR/MOV05.PMF | 9c575d9130989bc65fe79b768f80140bbc522ab9f3eb6c3ad0ef00f9528cc694 | anuncio de Hayarigami | Logo 流行り神, 警視庁怪異事件ファイル; advertencia de ficción, imágenes de acción real, disponible para PSP y PS2. |
| /PSP_GAME/USRDIR/MOV06.PMF | ed2c9dbc5b3ee937b1eeec15cc633c23f6cf5444ba763a26a908ccf7ecc9fad5 | anuncio de Disgaea 3 | Demostraciones de combate, ウェポンマスタリー, ジオブロック, 戦闘基地「凶室」, logo Disgaea 3 y publicidad. |
| /PSP_GAME/USRDIR/MOV07.PMF | 07f5165e4701f7194584140db649e2bc2a03c467e0fa8b9db32d76e0fac1a9de | anuncio de Hayarigami 2 | Logo 流行り神2, 警視庁怪異事件ファイル, plataformas PSP y PS2, texto de venta. |

## 7. Siguiente comprobación

1. Obtener ISO P14 exacta (o instalar EXE P14 con originales verificados) y cotejar SHA global.
2. Comparar los 20 rangos fijados, luego extraer TXPPACK, START, ANM y MAPPACK; comparar planos descomprimidos, paletas y regiones, no solo contenedor LZS; cotejar todos los deltas históricos por preimagen/destino. 3. Identificar por inspección visual los recursos originales con texto; distinguir traducción parcial, no lingüístico y nueva edición. 4. Probar en PPSSPP en contexto, incluyendo noticias, créditos, batalla, Asamblea, cartas y DLC. No modificar ISO ni maestro en esta auditoría.

## Fuentes fijadas

- [patcher/rc12t/assets/chapter_overlay.json](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/patcher/rc12t/assets/chapter_overlay.json)
- [patcher/rc12t/assets/names_rc12p.json](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/patcher/rc12t/assets/names_rc12p.json)
- [patcher/rc12t/assets/approved_prologue.json](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/patcher/rc12t/assets/approved_prologue.json)
- [releases/QA_CARATULAS_V93_U07.json](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/releases/QA_CARATULAS_V93_U07.json)
- [translation/es/graphics/visual02/ROTULOS_EDITADOS.tsv](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/translation/es/graphics/visual02/ROTULOS_EDITADOS.tsv)
- [translation/es/graphics/visual03/ROTULOS_EDITADOS.tsv](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/translation/es/graphics/visual03/ROTULOS_EDITADOS.tsv)
- [translation/es/graphics/visual04/FONDOS_REVISION_DETALLE.tsv](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/translation/es/graphics/visual04/FONDOS_REVISION_DETALLE.tsv)
- [tools/anm/lote07/CANDIDATOS_ACTUALIZADOS.tsv](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/tools/anm/lote07/CANDIDATOS_ACTUALIZADOS.tsv)
- [translation/es/revision/V52_INVENTARIO_AUDIOVISUAL_PMF.tsv](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/translation/es/revision/V52_INVENTARIO_AUDIOVISUAL_PMF.tsv)
- [translation/es/graphics/dlc01/parche_dlc_visual.json](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/translation/es/graphics/dlc01/parche_dlc_visual.json)
- [patcher/rc12t/engine.go](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/patcher/rc12t/engine.go)
- [patcher/rc12t/chapter_overlay.go](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/patcher/rc12t/chapter_overlay.go)
- [patcher/rc12t/manifest_expected.json](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/patcher/rc12t/manifest_expected.json)
- [rom_hacking/v94_rc13d_layout/QA_RC13D_P14.md](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/rom_hacking/v94_rc13d_layout/QA_RC13D_P14.md)
- [rom_hacking/v94_rc12p_names_integration/RECUPERACION_ACUMULATIVA_20261209.md](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/rom_hacking/v94_rc12p_names_integration/RECUPERACION_ACUMULATIVA_20261209.md)
- [rom_hacking/v94_rc12u_spacing/QA_RC12U.md](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/rom_hacking/v94_rc12u_spacing/QA_RC12U.md)
- [tools/anm/lote07/README.md](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/tools/anm/lote07/README.md)
- [audits/EDICION_VISUAL_NATIVA_01.md](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/audits/EDICION_VISUAL_NATIVA_01.md)
- [audits/AVANCE_ANM_07_20261204.tsv](https://github.com/ARivas3008/Disgaea-2-traducci-n-/blob/a7a32c80da901727be925d246a467249341f2926/audits/AVANCE_ANM_07_20261204.tsv)
