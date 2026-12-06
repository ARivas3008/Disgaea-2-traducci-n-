# V94-RC08 — Banco narrativo en disco

Base canónica b1a74be6f8069c9b35ba58cb6f1f47a2f911f638 intacta. Variante 910: segmento residente 145231 → 3844 bytes, 2817 filas en disco, 22 grupos del ritual y 44 filas comprobados en PPSSPP sin errores registrados de lectura o memoria. Grupo 23 no certificado (timeout).

Ampliación: 1009/1584 base + 26/120 DLC = 1035/1704. Quedan 669. Se conservan 910 claves previas y los IDs de 2817 filas, se reutilizan los glifos nativos 【】♪ sin cambiar las texturas. Los 18 EDAT han sido reconstruidos, no certificados en ejecución. La candidata 1035 supera arranque/menú/carga inicial; no está certificada globalmente.

## Reconstrucción

Generar MASIVA.iso y QA.json con v94_canonical/build_mass_narrative.py. Después:

    python rom_hacking/v94_rc08/disk_bank.py MASIVA.iso RC08_910.iso
    python rom_hacking/v94_rc08/extend_narrative.py ORIGINAL.iso MASIVA.iso QA.json DLC_JP SALIDA QA_EXT.json EBOOT.ELF
    python rom_hacking/v94_rc08/disk_bank.py SALIDA/staging.iso RC08_1035.iso --qa QA_EXT.json

No ejecutar staging con banco residente. Se conserva el script local probado y el punto de entrada portable con cambios de rutas únicamente. Consultar QA_RC08.json e inventario. Resolver controles y alineaciones pendientes; conservar presentación aprobada y maestro íntegro.
