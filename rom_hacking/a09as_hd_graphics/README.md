# A09AS — edición gráfica HD experimental
Base acumulativa A09AR (diagnóstico de vídeos no aprobado en Android), sin modificar ejecutable, vídeos, TALK ni otros recursos aprobados. Auditoría previa de 34 TXP modificados y 58 texturas ANM únicas modificadas respecto de JP (157 registros físicos). Selección visual de diez rótulos, no afirmación de auditoría de todos los gráficos del juego.
 
| Rótulo | ANM ID | Tratamiento |
|---|---|---|
| APROBADO / RECHAZADO | 9003 | Tipografía 8x, tamaño común, sufijo compartido, ajuste X de los 32 fragmentos animados; UV y demás atributos intactos |
| A FAVOR / EN CONTRA | 9003 | Dos copias físicas de cada rótulo |
| ASAMBLEA OSCURA | 9003 | Restaurar borde/patrón original JP, mantener fondo beige sólido, eliminar restos en el campo central |
| CULPABLE | 9004 | Letra y contorno nativo mediante máscara de cobertura |
| NIVEL ↑ / ¡MIRA! / ¿AYUDA? | 9002 | Letra y contorno adaptados a celdas de animación, sin modificar bocadillos |
| DIFICULTAD | 9007 | Tres celdas con letras completas, estrella sin cambios |
 
Fuentes: Oswald Bold y Nimbus Roman Bold; máscaras a 8x, Lanczos, cuantización 4bpp a la paleta nativa, no IA generativa. Comparativa y maestros privados en Drive. Se actualizan las copias en ANMPACK, START_VM y START_JP (ISO + 18 EDAT, cinco variantes); cada LZS recomprimido sin referencias de solapamiento, descodificado y comparado con el objetivo. No se desplazan extents. ANM: UV/paletas conservadas. Paquetes no afectados idénticos, xdelta aplicado desde JP y comparado byte por byte con A09AR + overlays.
 
## Recuperación
Requisitos: originales aportados por el usuario, Python 3 con Pillow/NumPy, fuentes Oswald Bold y Nimbus Roman Bold en rutas declaradas, compilador C++. Colocar en el directorio de este código JP.iso, A09AR.xdelta y A09AN_DLC.zip (SHA-256 fijados en el generador). Compilar `g++ -O3 lzs_encode_compat.cpp -o lzs_encode_compat`, ejecutar `python build_a09as.py`. El generador reconstruye A09AR.iso cuando no está presente, genera ISO de prueba, xdelta completo y 18 DLC. La fecha del contenedor ZIP puede variar si se vuelve a empaquetar; el inventario contiene hash de cada EDAT. No distribuir ISO resultante. 
- [Xdelta acumulativo privado](https://drive.google.com/file/d/12Lr_Lwc5xDn200JRSqnTnPlTB8CMnVPx/view)
- [18 EDAT privados](https://drive.google.com/file/d/1kv0v4Xl1ZH4rx54FLWSykk2qUXkHlcH0/view)
- [Maestros HD y comparativa privada](https://drive.google.com/file/d/15VS8Zn--l7nQ_R1fcknqAcGjpMPNA7sE/view)

SHA-256 verificados localmente y en Google Drive:
- xdelta 9b9835fe08bda5206721ae9094c9788656c1c38bc5982f10a99bc87c909bc641
- DLC ZIP def3342d6075779f27ada5ab2c16d14e81de71f2f09a28db0d6755686b5612e5
- maestros ce06c4ec0c088f3457ae24792db945b8e4974548b58ae08c39080d44b81cc3e1

## QA
Arranque limpio PPSSPP 1.20.4 Linux: menú español Empezar/Continuar/Opciones observado a los 40 segundos; START_JP completo 9.818.496 bytes verificados idénticos en RAM nativa. No se certifica inspección visual de la votación, nivel de combate ni activación de DLC. No se declara lista para distribución definitiva ni aprobada. A09AR sigue sin aprobación en Android.
