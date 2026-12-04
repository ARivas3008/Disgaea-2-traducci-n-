# ANM04 — Noticias y presentadores
36 filas de texto, 69 ocurrencias de filas, 17 atlas únicos, 35 planos 8bpp y 18 miembros ANMPACK. Se reconstruyen fondos por interpolación local en espacio premultiplicado y se cuantizan a la CLUT original; los rótulos divididos de Pleinair se editan con la unión virtual del tramo de 512 px y su continuación 70 filas abajo. Se conservan dimensiones, paletas, referencias y píxeles exteriores a los rectángulos. Tipografía aproximada. Se revisaron las previsualizaciones, no la ejecución del motor ni todas las variantes CLUT.
130630 bytes/índices distintos nuevos. ANM04: 35 rangos. ANM03–04: 45 rangos sin solapamiento, incluyendo los 10 anteriores. Aplicación/reversión del acumulado comprobadas en una copia de ISO con SHA256 exactos, tabla NISPACK intacta y 18 miembros releídos. Regeneración ANM04 comprobada con las funciones del script entregado, SHA destino coincidente.
61 candidatos heredados: 17 nuevos editados, 5 anteriores editados, 2 anteriores provisionales de composición, 22 créditos por cotejar duplicados, 14 candidatos pendientes de detalle y 1 START parcialmente editado. 788 sin texto evidente en miniaturas no certificados. No se ejecuta PPSSPP.
## Uso
python generar_anm04.py original.iso ANM04.json
python tools/aplicar_parche_visual.py original.iso salida.iso --patch parche_ANM03_04_acumulado.json
Usar exclusivamente la ISO original verificada; no aplicar sobre Visual 05 ni otro parche. El acumulado no incluye START69, FontB, DLC02 ni reinserción narrativa. No se distribuyen ISO, fuentes ni arte original.
