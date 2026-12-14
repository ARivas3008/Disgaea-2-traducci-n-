# Inventario de entrega acumulativa P14 → P15
Este índice fija los recursos que deben conservarse para distribuir un único parcheador desde la ISO japonesa original, nunca un actualizador que requiera P14 instalada. P14 conserva los avances previos, no implica que toda la traducción esté certificada al 100%.

`INVENTARIO_ACUMULATIVO.json` distingue 18 archivos de fuente/planes ya publicados de 14 payloads históricos ausentes. No equivale a un ZIP de deltas completo. Las rutas y los hashes históricos proceden de backups/RC13C/MANIFEST.json; los blobs publicados fueron cotejados con el árbol Git del commit indicado.

## Entrega exigida por el usuario (2026-12-14)
- EXE autónomo Windows x64: original JP → P14 íntegra → todas las correcciones P15 verificadas, con DLC opcionales.
- Publicar **todos los deltas necesarios** (históricos y nuevos) con rutas, tamaños y SHA-256, manifiesto, fuentes reproducibles y versión fija. Un paquete solo de cambios recientes no cumple el requisito.
- Verificar que las descargas publicadas coinciden con el inventario y que una instalación limpia reproduce el SHA final; incluir pruebas con/sin DLC, regresiones P14 y correcciones nuevas.
- No incluir la ISO ni EDAT/ELF comerciales completos. Publicar deltas propios permitidos y recursos autorizados; cualquier limitación de publicación debe quedar explícita.
- No marcar como entrega completa hasta recuperar los 14 payloads, integrar las rutinas pendientes y generar/verificar los nuevos deltas y EXE. No existen nuevos binarios de entrega en este commit.

Recuperación: rom_hacking/v94_rc13d_layout/recover_p14.py; comprobación de fuentes aportadas: QA_RC13D_P15F_RECOVERED_INPUTS.md. El EXE o ZIP auténtico P14 y la ISO japonesa íntegra siguen siendo los insumos pendientes. 
