# V93-S01 — Consolidación estática de sistema y FontB

**Candidata de ingeniería, no versión final ni certificación de motor.** Se construyó desde ULJS00183 sin ROM ni recursos originales publicados. El modo predeterminado conserva InProgramTxtDB.dat original. El modo experimental recompone la tabla variable, pero se observó una selección incorrecta de textos en el menú de título. El modo conservador también mostró una selección incorrecta en japonés; no debe llamarse una versión jugable validada ni atribuirse el defecto exclusivamente al nuevo DB El control con la ISO original mostró las opciones correctas; ambas candidatas presentan una regresión real.

## Reproducción

Requiere Python 3.11+, numpy y g++ C++17. Extrae legalmente la ISO japonesa y los 18 DL_JP_00.EDAT ... DL_JP_17.EDAT junto a PARAM.PBP en una carpeta de entrada. No uses los DLC estadounidenses.

```sh
python -m pip install numpy
python rom_hacking/v93_s01/apply_system.py original.iso DLC_JP salida_v93 --accept-runtime-regression
# Sólo investigación del fallo de selección de cadenas (NO distribuir como release):
python rom_hacking/v93_s01/apply_system.py original.iso DLC_JP salida_experimental --accept-runtime-regression --experimental-variable
```

La carpeta de salida debe ser nueva. Las entradas se conservan intactas. El compilador C++ reconstruye LZS y cada salida se descomprime y comprueba. Se verifica la huella SHA-256 de la ISO original, los cinco START y EDAT originales, la receta FontB por hashes y la proyección exacta del PATCH_PLAN V92-P02. El manifiesto QA.json generado localmente contiene todas las excepciones por campo, los hashes por miembro, los desplazamientos desbordados y los 18 EDAT agrupados por cinco variantes.

## Resultados realmente ejecutados

- 2.697 campos fijos escritos + 5 idénticos; 1.204 desbordamientos conservados intactos.
- 1.090 cadenas variables escritas + 15 idénticas en la candidata experimental (bloqueadas para modo predeterminado).
- 42 glifos FontB históricos recuperados exactamente, sin redibujar.
- 5 variantes, 18 EDAT y PARAM.PBP verificados; no se reemplazan campos divergentes por identidad posicional solamente. 304 ocurrencias divergentes entre las cinco variantes permanecen intactas.
- Se verificó reversibilidad de recursos descomprimidos, ISO y EDAT con el original local; no se distribuye un respaldo propietario.
- La ISO experimental y la conservadora arrancaron en PPSSPP 1.20.4; se alcanzó el título y se observaron etiquetas incorrectas. No hay aprobación de motor.
- El resto de la narrativa, mapas, animaciones, audiovisuales y modificaciones gráficas anteriores no se incorpora en este lote. No reemplaza el histórico acumulado. No modifica EBOOT, scripts o recursos fuera de las tablas/font.

## Estado

Candidato estático 3.807/6.108; modo conservador 2.702/6.108. Ninguna de estas cifras es una certificación funcional global. El maestro permanece V90-P09, sin reescribir traducciones. Los 1.204 desbordamientos se detallan en OVERFLOW.json; los 1.097 restantes no han sido procesados. QA_SUMMARY.json contiene las huellas ejecutadas, y el script genera el manifiesto íntegro reproducible. Los binarios comerciales no se suben a GitHub.
