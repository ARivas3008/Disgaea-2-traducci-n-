# Lote visual 02 — interfaz y recompresión LZS localizada
Parche acumulativo compatible con ULJS00183 v1.02. Conserva el lote 01.
- sys2.txp: スキップ → OMITIR.
- sys5.txp: ATTACKS → ATAQUES, TOTAL COMBO → COMBO TOTAL, DAMAGE → DAÑO, turn → turno.
- number.txp: 前科 → ANT., 犯 → DEL., 賛成 → A FAVOR, 反対 → EN CONTRA, NEXT → SIG., RARITY → RAREZA, POP. → POB., POW → POD.
- state2.txp: RARITY → RAREZA, POP. → POB., COUNTER → CONTRA.
- bg001.txp: PRESENTS → PRESENTA, reutilizando la A original de SOFTWARE.
17 rótulos en cinco TXP; dimensiones, cabeceras, paletas y píxeles ajenos a rectángulos editados conservados. Los cuatro atlas internos pertenecen a START_JP.LZS y START_VM_JP.LZS. Se reconstruyeron seis tramos del flujo LZS a longitud exacta, alineados con tokens originales, conservando el resto del flujo. Descompresión completa verificada: 47 de 51 miembros idénticos, cuatro editados. Tamaños originales de archivos: 5012594 y 1399871 bytes.
## QA del parche
23 rangos ISO no superpuestos, 199323 bytes diferentes acumulados (23818 nuevos).
ISO original SHA-256: afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55
ISO destino SHA-256: 70bf2554e0b52279f763103b19e1f4c5f2580d8b9f291876847803437302803a
Aplicación y reversión sobre copias ejecutadas con código 0 y hashes exactos.
ZIP local Disgaea2_Edicion_Visual_Nativa_02.zip (323730 bytes), SHA-256 b66f5767f399bc968e3e6ffa3d30eb99496fd34a151df547ad41ad7daf016f62.
## Noticias: candidatos contextuales sin implementación
bg302.txp: なぞの模様 = Símbolo misterioso; 怖い顔 = Rostro aterrador; 強い腕（一億馬力） = Brazo poderoso (100 millones de caballos de fuerza); ヘタレ = Cobarde; 逃げ惑う人たち = Gente que huye despavorida.
bg307.txp: そのまましばらくお待ちください = Por favor, permanezcan a la espera.
bg315.txp: アップダウンQ = Sube y baja Q (resto de inscripción pendiente).
No se modifican esas ilustraciones; se propone subtítulo contextual para preservar el arte original. No se cuentan como edición nativa.
## Límites
Tipografía aproximada y abreviaturas ANT./DEL., POB., POD. y CONTRA sujetas a cotejo contextual. No se certifica renderizado del motor. Pendientes restantes gráficos, DLC, fuentes y subtítulos nativos. Sin betatesting. No se publica ROM comercial ni arte original.
