# RC12P — regresión de alcance de la prueba acumulativa

El usuario detectó correctamente que los diálogos seguían en japonés. Las capturas de Adell y Mamá de la prueba Now Loading demuestran únicamente la ejecución del remapeo de nombres y del prólogo, no la conservación del acumulativo.

## Comprobación de la ISO ejecutada
`rc12p_soundflag_diag.iso`, SHA256 c8f638ebe615a728ad3b2edf088385e2f9db94ada8e1dc8888fd239afa07bee9. Se releyeron sus directorios ISO9660 y recursos completos disponibles:

| Recurso | Hash de la prueba | Checkpoint histórico |
|---|---|---|
| SCRIPTPACK.DAT (3362798 B) | 9fdf5b66163047b999d84519a8e26d4c1405a4471d3bed3b1c1b9183f1d68812 | RC11O db3c6660948b747eb9f8e027e40b0262d82d7ddf75680c8eb2030fc628e7ad0a |
| START_JP.LZS (5012594 B) | 16ee1a4d54e714a4583db53b88574573f3a11074506fb31f77ee822840860b18 | RC11O b018f6c5e6569e06afc602dee43e6db6da31c8fe7cfbab432cd7ad8b3fb90925; RC11T debe tener su delta tipográfico posterior |
| EBOOT.BIN | d4048cc506d6429410b983fd6186e7d18ef146b200a5a5eafeb4daada5ed7191 | RC11O 8469321d6afb3aa52e7f9de7380d830c8a6fb89f9ee4531f83bea928d7b38602, antes del remapeo |

Los dos primeros son originales JP, no una pérdida de traducción del maestro V90-P09. El EBOOT se obtuvo del original descifrado con el remapeo RC12P y la sonda de sonido diagnóstica, no del EBOOT acumulativo RC11O. El relleno del final de la ISO no es contenido auténtico. Resultado: **NO ACUMULATIVA**. No usar para distribución ni para certificar diálogos, paginación, fuente o DLC.

## Recuperación verificada
En las ramas main, base-canonica-acumulativa-rc12f y rc12p-nombres-integracion se comprobaron las rutas patcher/windows/assets/manifest.json, base.d2p.gz, font_base.d2p.gz: ausentes (404). El código y el atlas RC12P sí están en rc12p-nombres-integracion. Los archivos RC11T (12835840 B) y RC11O_RC11R (12811776 B) figuran en la Biblioteca, pero la materialización autorizada devolvió que no existe una ruta de acceso a sus bytes. No se ha recuperado el contenido del EXE. El actualizador RC12F de 2375168 B no contiene la base narrativa. El ZIP original JP montado sigue incompleto. No generar ni probar otro reemplazo gráfico sobre una base JP como si fuera acumulativo.

## Puerta de aceptación obligatoria para QA
1. Recuperar RC11T exacto o reproducir los checkpoints de RC11O/RC11R y la normalización RC11T desde las fuentes fijadas. Verificar el delta base SHA256 7878612e110d8b621311b7fe01dbb5c77e9a44ae8aceb4b80e1028cdc932d164; ISO intermedia RC11O 862767104 B y SHA256 0ae0306931827e5a602e6a0f96af42b8ff90163bee20363491c504fa9df400e6.
2. Aplicar la capa de fuente RC11T con su manifiesto recuperado, conservar PACK, EBOOT y todos los cambios previos; aplicar 17 carátulas, FIN, prólogo RC12F y finalmente RC12P como unidad de textura y remapeo. No sustituir el EBOOT acumulativo por el original descifrado.
3. Comprobar el PACK final contra el checkpoint RC11O; verificar START final contra el manifiesto RC11T, EBOOT fuera de los nuevos rangos contra la base acumulativa y los 20 destinos gráficos. Verificar 18 DLC opcionales y sus 5 variantes. No confundir una ISO con tamaño nominal y hash alterado por relleno con el original íntegro.
4. Ejecutar el acumulativo en PPSSPP y comprobar primero evento 101 en español (Adell: «Oye, ¿de verdad vas a hacerlo?»), nombre, paginación, fuente, escena y cambio de interlocutor. Continuar con la matriz de 22 identificadores. No certificar imágenes si el texto permanece JP.

No se ha reconstruido ni ejecutado el acumulativo completo en esta revisión. Se conserva la rama canónica sin modificaciones. release_allowed=false.
