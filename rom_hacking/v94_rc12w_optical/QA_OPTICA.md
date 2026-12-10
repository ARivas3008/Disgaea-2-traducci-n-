# RC12W — Auditoría óptica de FontB
Se reconstruyó RC12U desde la ISO japonesa original completa, SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55. START RC12U exacto 5efdb602d1ef636de24252b6f4f5762321e0fedc577677cace602facc2f44def. Se extrajeron 106 glifos nativos 14×14, incluidas 73 letras, mediante FNT/FTD y desentrelazado TXP. Paleta verificada: RGB blanco, alfa de 0 a 255 en 16 niveles. No se generaron letras ni se alteraron sus píxeles, altura o tamaño.

## Método
Avance base ancho de tinta +1. Se ensayan -2, -1 y 0 píxeles por par. El -2 se limita al criterio estricto de perfiles; -1 permite adyacencia de borde tenue si no hay intersección de tinta y los núcleos de alfa >=8/15 tienen al menos una columna de separación por fila. Umbral óptico provisional; requiere aprobación visual. El espacio de palabras queda independiente, avance 3 px. Sin +1 necesario en esta matriz de partida. No se fuerza una distribución.

| Ajuste | Estricto RC12V | Óptico RC12W |
|---|---:|---:|
| 0 | 3962 | 1123 |
| -1 | 1088 | 3927 |
| -2 | 279 | 279 |
| Total | 5329 | 5329 |

Se comprobó ausencia de intersección de tinta por fila en todos los pares seleccionados y de colisión entre letras no adyacentes en 389017 tríos. Esto es QA geométrico estático, no certificación estética o de motor. Muestras de avance nativo: Vene 32→29, Guía 28→25, Mundo 40→36, Objetos 54→47, Solange 52→46, Anim. aliados 80→72, Anim. enemigos 92→83. Los truncamientos por buffers o límites de longitud son un problema separado.

Reproducción: python audit_optical.py START_JP.LZS salida_auditoria. Tabla binaria mapa + ajustes SHA-256 ffb7ec3d04f68f9f36b7f2ace470bd5afea3d5a07be4cdefe4a7a678cbb90cf8. Evidencias privadas ZIP RC12W_Glifos_Pruebas_Visuales.zip (117 archivos, 614370 bytes, SHA-256 328ef48fbda9fbba5794cfe037e6af9bca0c8f6431501439a64e1c4e1a500a7b). Incluye extracción nativa, 106 PNG individuales, comparación de 21 palabras, pruebas de 12 pares, tira a 1:1 y TSV/JSON. No se publica el atlas comercial completo en GitHub. La corrección óptica se mantiene como diagnóstico; no instalada ni probada en PPSSPP. No se modifica la rama canónica ni se certifica el parcheador nuevo.
