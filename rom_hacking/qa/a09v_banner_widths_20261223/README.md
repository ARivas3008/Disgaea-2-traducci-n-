# A09V experimental – medida de carteles y habilidades

Base A09U acumulativa. ISO de origen japonesa original. Solo cambia EBOOT.BIN.
No se publican ROM, recursos originales, ni estados guardados.

## Diagnóstico
El medidor 0x08921530 reconocía marcadores de banco de ocho caracteres, pero su tabla
de 220 entradas no cubría todo el rango de textos. El dibujado 0x088a8748 sí resolvía
1683 entradas y las 24 excepciones residentes. Para el identificador 1091 la medida
anterior era 120 px, frente a los 144 px del texto resuelto. Frame suma 16 px.
Se identificaron tres rutas de la Asamblea y el cartel de habilidades como consumidores:
0x08944674, 0x08944704, 0x0894478c, 0x08944820, 0x089448ac, 0x08944934,
0x08947e90, 0x08947f1c, 0x088c19e4.

## Cambio
En 0x089215b4 se sustituye solo el lookup de medidas con una tabla de 1683 entradas.
Los textos directos y marcadores inválidos conservan la ruta anterior de medición.
Los 102 textos mayores de 464px conservan el fallback anterior; no se cambia
la lógica de salto de línea. No se cambia el contenido de las traducciones, ni los atlas,
ni las correcciones previas.
Auditoría estática: 81 propuestas, 61 de más de 132px (máx. 190px);
372 nombres de habilidades, 90 de más de 132px (máx. 263px).
Máximo marco de los dos grupos: 206px y 279px.

## Verificación
- Unicorn: 1683 marcadores, 9 entradas negativas, caso 1091: de 120 a 144.
- Parche acumulativo y reconstrucción desde el XDelta A09O, byte por byte.
- Aplicación independiente sobre la ISO japonesa: hash exacto en QA_A09V.json.
- PPSSPP: acceso real a Asamblea con estado antiguo; el estado restaura código viejo.
  La revisión visual de todos los carteles y los de habilidades no se completó.
- No se verificó la separación interna de APROBADO, el desplazamiento independiente
  de cada glifo, la paginación o la doble música de batalla. Los DLC no cambian.
- Requiere las dependencias ya existentes fit.py (rom_hacking/a09f), probe.py y vcdiff.py
  (directorio de QA anterior), además de la base privada verificada.
