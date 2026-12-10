# Respaldo acumulativo RC13C

Estado: **manifiesto publicado; los dos ZIP binarios aún no están transferidos**. La conexión GitHub disponible acepta blobs por contenido, pero no recibe directamente archivos del almacenamiento local de la conversación. No declarar recuperación remota completa hasta comprobar ambos ZIP.

Los paquetes contienen 12 deltas históricos (base, DLC y fuente), los dos planes comprimidos RC13A/RC13B y el código exacto de RC13C, incluida la tabla de 910 nombres. No incluyen ISO ni EDAT completos. No se certifica una release final.

## Recuperación de desarrollo
1. Subir ambos ZIP sin cambiar sus nombres a `backups/RC13C/` de la rama `rc12u-espaciado-nativo`.
2. Ejecutar `python restore.py directorio_nuevo` desde cualquier ubicación; el script lee MANIFEST.json y los ZIP junto a él, valida SHA-256 y tamaños, y extrae el árbol exacto del parcheador en un destino nuevo.
3. Compilar desde el destino con Go para Windows x64 (CGO desactivado); verificar instalación desde los originales japoneses y SHA-256 final según MANIFEST.json. Esta recuperación de desarrollador no cambia el requisito de un EXE autónomo para el usuario.

El código y la lista de nombres RC13C ya están en `rom_hacking/v94_rc13c_names/`. La rama canónica no se modifica.
