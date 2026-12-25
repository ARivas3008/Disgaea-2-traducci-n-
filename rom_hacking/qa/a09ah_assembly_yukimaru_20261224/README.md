# A09AH — Asamblea y diálogo de Yukimaru (24/12/2026)
Base A09AG autenticada; acumulativo directamente sobre ISO JP ULJS00183 original. No modificar EDAT ni guardados.

## Correcciones
- anm9003.lzs: los rótulos APROBADO/RECHAZADO reutilizan los píxeles indexados de las letras españolas ya existentes. Altura de celda 37, ancho de glifo 13, separación 2; A, R y O repetidas comparten exactamente los mismos índices. Se conserva la paleta, UV, las demás teselas, alfa y tiempos. Se ajustan las 32 transformaciones para unir y centrar las piezas en ambas animaciones. Se utiliza el mismo factor horizontal para todos los glifos.
- InProgramTxtDB.dat, registro 575, exclusivo de creación: abreviación «Enem. derrot.» (122→77 px medidos). Las otras dos ocurrencias conservan el texto íntegro.
- talk06_jp.dat, registro 922, evento 602: la frase no estaba repetida en los bancos A09AG. Se elimina la dependencia de los cuatro marcadores en ese grupo, convirtiéndolos a texto inline y reflujo 3+1; ancho medido 299, 270, 309, 200. Historial y palabras intactos; no se cambian los otros registros, control de página ni voces. La causa precisa del síntoma gráfico aún no se ha reproducido en PPSSPP.
- Zombi: NO corregido ni certificado. Las cuatro entradas de personaje, sus campos no textuales y anm2031/2032 son iguales a JP (véase verificación). Se mantiene el sprite intacto; se necesita un estado guardado en esa pantalla para identificar si el fallo es de carga, dibujo o un estado transitorio.

## Validación
Reconstrucción integral y hash del resultado comprobados; 44 de 47 archivos ISO byte a byte intactos; el único miembro cambiado de cada contenedor es el identificado. EBOOT, bancos de audio, DLC anteriores y animaciones del zombi intactos. Previsualización estática del atlas inspeccionada, no captura PPSSPP. No se afirma que la prueba estática certifica la presentación en juego. DLC A09AG sigue siendo compatible al mantener EBOOT y sus bancos sin cambios.

## Reproducir
Copiar fix_ah.py y verify_ah.py a un directorio de trabajo. Copiar `tools/reflow_ag.py` y las dependencias `probe.py`, `vcdiff.py`, `native_b.py`, `fit.py`, `pag_probe.py`, `probe_more.py`, `fix_vote.py`, `make_recovery_v.py`, `exact_lzs.cpp` desde `rom_hacking/qa/a09ab_vote_pagination_20261223/`. Python 3 con numpy y scipy; compilar `g++ -O2 -std=c++17 exact_lzs.cpp -o exact_lzs`. Proporcionar JP.iso y A09AG privada. Ejecutar `python3 fix_ah.py JP.iso A09AG.xdelta A09AH.xdelta`. Los archivos de entrada se comprueban por hash. El verificador asume el nombre JP.iso, A09AG en ../library-read-* y un xdelta con AH en el nombre.
Este commit contiene código e informes, no ISO, DLC ni recursos binarios. El parche acumulativo privado se entrega por separado.
