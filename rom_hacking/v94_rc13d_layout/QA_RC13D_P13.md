# RC13D-P13 — Geometría selectiva FontB (2026-12-14)

Base P11 ISO d9aab4138f3e8abb4f94c839d80d6c64180118e4ce9fbaaade26faee3b77ab89; ELF 7e18b2a342adb88ff53bc8713082b8810ad9ef2fa673a9b1a956152b7e91fe63. P13 ISO 04215ff15fcb71fdde5e37408342c5ce998c178afe9971337bae7929759c8b69; ELF 150c0b15465809ab8c9930c161f049e394d98549a9d37d7e5d13203927e0943c.

## Delta
12 sitios, 96 bytes modificados, sin ampliar segmentos. Se conservan los lookups de IDs constantes y se reemplazan las llamadas al medidor nominal de esos puntos por el resultado específico de RC12Y. ID99: cuatro sitios, las tres líneas del aviso tienen avances estimados 208/246/292 px; se usa 300 px para el máximo con margen adicional de 8. Geometría calculada antes x=-107/ancho=695, después x=82/ancho=316. ID74: 224→95; ID172: 210→87; IDs767 y 768: 105→46 y 105→44, tres sitios por ID. No hay sustitución universal del medidor ni adaptación de cadenas variables. No se cambian los bancos, las traducciones, la fuente, imágenes, vídeo o sonido. Cada cambio exige SHA del ELF, SHA de ISO, bytes anteriores, lookup y ID previstos; el resultado debe coincidir con los hashes exactos.

## QA
TestGeometry24 PASS (reconstrucción exacta del ELF y rechazo de preimagen corrupta). Instalación acumulativa desde ISO japonesa original completa con DLC, código de salida 0. ISO resultante igual a la reconstrucción P13 independiente. Los 18 DLC coinciden con hashes P07 y PARAM.PBP permanece intacto. EXE Windows x64 compilado; no se ejecutó Windows real ni PPSSPP en esta tanda. No se desactivó el audio ni se omitieron recursos. Cálculos de geometría estáticos, no evidencia visual. Pendientes: ventanas afectadas en gameplay, medidor general con expansión, caracteres multibyte, descripciones de ancho extremo y reproducción de hospital/combate. No se confirma eliminación de «paliza».

## Entrega
Los cinco archivos nuevos/modificados de integración coinciden por blob SHA local/remoto.
- EXE 28175360 bytes SHA256 74130edd197cb84b529e420d8d4fc2e28037c848a4a1ba87475ca06c59b3b769
- Delta/fuentes ZIP 13634 bytes SHA256 87d222198847c47d664705090a986a68bdbf7c801b9d05a3b0e91c10a203314d
- Respaldo acumulativo ZIP 35495719 bytes SHA256 c68447f622319d1d92d97cbf59dfd4b364e3986c1daa68464134dc5decc8ad3e

El delta P13 está íntegramente representado por geometry24_plan.json. Los binarios históricos permanecen en el respaldo acumulativo local. No se publica ISO, EDAT ni ELF completo. runtime_certified=false; release_allowed=false.
