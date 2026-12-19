# A09G acumulativa — gráfica nativa y auditoría general

19/12/2026. Experimental; basada en **la A09F efectivamente entregada**, no en una compilación intermedia. No requiere aplicar A09F antes.

[Parche acumulativo A09G](https://chatgpt.com/library?file_id=libfile_63dff08a18b88191b8b2e21009085b31&account_id=personal)

## Cambios
- TXPPACK / wbg11.txp: se utiliza el logotipo latino de la fuente USA suministrada; subtítulo español «Días del héroe oscuro» dibujado en la cuadrícula nativa, sin IA, sin reescalar y sin añadir colores a la CLUT. Se conserva el formato de almacenamiento lineal JP.
- EBOOT (atlas 4 bpp 256×256): NV, PV, PH, ATQ, PRE, VEL, SL; Fallo, Cargando..., SIG., Nivel, ¡SUBE!, ¡BAJA!, GUARDIA DEF/VEL/RES, ×10k y ×100M. CLUT original intacta. No se alteraron los recursos manuales aprobados de sys2, sys5, item, state2, number, waku y bg001.
- 120 opciones Extra Gain → Aprendizaje extra en 17 tablas de diálogo y 17 referencias gramaticales a «Bonificaciones».
- 14 textos del banco de cadenas (asamblea, enciclopedia y descripciones) reescritos sin abreviar innecesariamente: anchura ≤426 px según métricas nativas. Se mantienen los controles y los slots de 112 bytes.

## Verificación
- El delta se reconstruyó desde la ISO japonesa original completa, y todos los bytes ajenos a los intervalos editados son iguales a A09F.
- PPSSPP 1.20.4: menú de título y extracción de ambas texturas con 0 píxeles diferentes dentro de sus dimensiones nativas; idénticas en A09G final. La prueba del emulador se realizó en compilación gráfica intermedia; no se ha probado todo el juego final.
- Auditoría estática: 47 archivos ISO, 1165 miembros, 615 LZS sin error de decodificación, 236 texturas inventariadas, 1843 referencias bank sin errores, 18 tablas/16136 registros de diálogo. Sin coincidencias de los patrones obsoletos ya auditados.
- Los tres únicos archivos ISO modificados son EBOOT.BIN, SCRIPTPACK.DAT y TXPPACK.DAT.
- Los DLC no cambian: conservar actualizador A09F.

## Reproducción local
Dependencias: Python, numpy, Pillow, scipy, fuentes URW Base35, utilidades nativas de las carpetas hermanas a09e y a09f. No se publican ISOs ni extracciones de recursos originales.
1. Reconstruir A09F desde JP original con el delta A09F entregado (SHA-256 0eedcd308d4e6b6d4fa8958fea573ad90b0b5f1494b18837446ba1741f42466d).
2. `python edit_g.py A09F_verified.iso USA.iso`
3. `python fix_terms.py A09F_verified.iso`
4. `python fit_bank.py A09F_verified.iso`
5. `python build_g.py A09F.xdelta JP.iso A09F_verified.iso A09G.xdelta A09G_final.iso`
6. `python audit_all_g.py A09G_final.iso JP.iso A09F_verified.iso`
7. `python verify_g.py A09F_verified.iso A09G_grafica.iso A09G_final.iso ruta_a_volcados_ppsspp` (opcional, requiere prueba intermedia y volcados del emulador).

Parche SHA-256: 6aedb5264a7a805aac778d40f5a266ab3493a6096ab1b1b251a938a18e5f4083  
ISO destino SHA-256: d0346e8083fb17c52ef7369f9db8738d12ed41f1b10593cf4c583b70cbc0125c  
ISO base JP SHA-256: afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55

## Pendientes de observación
Se mantienen inscripciones de ambientación/firma/caligrafía no legibles o sin traducción comprobada (bg121/bg621, bg312/atlas523, bg313/bg813, tcg0003, atlas552); no confundir iconografía con texto. El logotipo japonés incrustado dentro de MOV00 no se modificó, para no alterar el vídeo/música ya trabajados. Verificar magnitudes grandes ×10k/×100M en combate y todas las interacciones de rareza, panel compacto, sombras, daño, nombres/anchuras de las listas restantes. Los presupuestos de campos en audit_all.json son candidatos, no fallos visuales demostrados. El estado experimental no equivale a aprobación del usuario ni a cobertura visual del juego completo.
