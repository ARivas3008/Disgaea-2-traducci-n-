# Revalidación P14/P15 — 2026-12-14
Base de trabajo: 6d3ffee178d6e4b634d782adafb832f86072231e. Sin nueva ISO, EXE o deltas totales.

Se comprobó el ZIP de fuentes P14 (14506 bytes, SHA256 c26a7e23463f9cd50900b9497073e3a71f11c477576bf0955e0a58bd16208211), CRC correcto y 404 casos simulados P14 aprobados. Se comprobó el catálogo visual disponible por inventario ZIP (162 miembros). No se recuperaron payloads históricos adicionales.

En esta ejecución, el ZIP JP disponible mide 267878400 B; su cabecera local declara 404886462 B DEFLATE y 854360064 B descomprimidos. zipfile.BadZipFile: truncado. Del prefijo se extrajo START original (5012594 bytes, SHA256 16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18). No se sustituyó la ISO por un archivo rellenado ni se modificó el original.

Pruebas ejecutadas:
- go test -count=1 -v ./... del harness local: PASS TestReview26 (3 subpruebas), TestReview30ELF y TestReview30Members. E/S y compresión no probadas por este harness.
- unittest discover -v detectó un defecto del ejecutor test_review27_native.py: consumía el argumento discover durante la importación. Se corrigió mediante D2_ORIGINAL_START y se preservó la invocación directa con un archivo.
- Con D2_ORIGINAL_START apuntando al START original recuperado: 20/20 unittest PASS, incluida prueba real del glifo. Se conserva la distinción entre fuente original probada y P14 todavía no disponible.
- GitHub: 10 miembros exactos del delta P14 ya publicados, 14 gzip históricos no presentes en el árbol, ninguna release y siete artefactos antiguos de fuentes (no un acumulativo P14). La herramienta rebuild_p14_verified.py ya está publicada y sigue bloqueada por la falta de inputs.

Para el parcheador total se requieren los 14 gzip recuperados desde EXE P14 auténtico o respaldo, ISO original íntegra y completar los hooks nativos P15. No generar ni publicar un EXE parcial como acumulativo. release_allowed=false; runtime_certified=false.
