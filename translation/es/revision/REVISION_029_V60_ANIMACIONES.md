# V60 — Auditoría de asociación real ataque–animación

Se reabre V59: los candidatos por familia de usuario o proximidad numérica no demuestran qué recurso utiliza el motor. Se retiran del nuevo catálogo las asignaciones de relleno 9900, 7000 genérico y 8600 vecino. No se alteran catálogos previos ni ISO.

## ANM
Se recorrieron las 565 entradas de ANMPACK, SHORTANIMEPACK y CUTINPACK y los tres ANM comunes en START_JP, START_VM_JP y START_VM2_JP. Cabecera de contenedor de 16 bytes, contador LE32 a 0. Bloque: tamaño LE32, ID interno LE16 a +4, contador LE16 a +6; nueve offsets LE32 a +24. Primer offset 60, segundo menos primero = 8 * contador. Entradas de acción de cuatro LE16 (ID, inicio y fin candidatos, auxiliar). Semántica completa aún no certificada.
- 1323 bloques externos + 273 comunes = 1596 bloques; 22815 entradas de acción, 633 IDs internos y 343 IDs de acción distintos. Cero errores de lectura y rangos de acción invertidos. Los tamaños consumen cada contenedor exactamente.
- 489/500 registros char tienen coincidencia exacta de campo 0x4E con ID interno; 99/100 códigos distintos. Se localizaron los 16 registros sin coincidencia por nombre de archivo en V56, 14 en ANM comunes y dos en ANMPACK. Zenon (140): anm9002.lzs#0, anm8308.dat#9, anm8358.dat#0; Rozalin? (300): anm8161.dat#0, anm9010.lzs#0.
- Los 11 restantes usan código 254 (cañones, Sol Oscuro, puertas, interruptor y naves); la coincidencia por decena en V56 no demuestra su recurso.

## Scripts
script00.dat (SHA256 abe4cacbe51ac9fc4bce8ace3758595bed0b3e2e5d79bd19cde3b48b693f01c8): contador LE32 5435, tabla de offsets LE32, tabla de IDs LE32, payload a 43484. 5435 IDs únicos; 2307140 bytes repartidos entre secuencias, offsets ordenados. Búsqueda de patrón 0x21 + ID LE24: 3501 coincidencias en 1064 destinos; candidatos de referencia, no opcodes certificados.
Hipótesis 140000+ID: 146 habilidades; 150000+ID: 92; 300000+ID: 93. Unión 172/372; unión con coincidencia de nombre ANM ID+7000: 174/372 (46,77%). Otras 198 sin candidato numérico específico por estas reglas. No se prueba la selección del motor con estas coincidencias.

## Tablas de acción
humanaction.dat: 32 registros; monaction.dat: 22. Cabecera doble contador de 8 bytes, stride 54, relleno final cero. Comparación de los nueve valores LE16 de columnas 1–9 con IDs de acción en bloques cuyo ID coincide con columna 0: solo 6/486 coinciden literalmente; no es una regla general de resolución.

## Resultado
372/372 habilidades auditadas, 174 con candidatos numéricos específicos, cero secuencias exactas demostradas en esta fase. No se ha alcanzado 100% de asociación exacta. BOOT.BIN contiene ceros; EBOOT.BIN empieza por ~PSP y su código de despacho no fue analizado. Pendientes: interpretación de cargador y opcodes, selección de animación, validación PPSSPP. No se modificó la ROM.
ZIP local Disgaea2_V60_auditoria_animaciones.zip: índices de bloques y acciones, scripts, referencias candidatas, personajes, habilidades, tablas de acciones, QA JSON y README. Integridad ZIP comprobada. No incluye binarios originales.
