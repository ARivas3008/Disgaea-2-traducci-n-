# RC13D-P02 — Layout y filas del diálogo (experimental)

Partida de RC13C fde23f09a9f30d5f2d997dacd1e8ab4d2126bc9f63924eecff8df71f92b31c65 y P01 5ddaf32e2ff81472e62c27cab2c6af9da1a8b89c1673871a8e27dc34a89590cc. Resultado fd156cd405fbf2faf26f1bc556c5640868e985a57d5ce73bc7dcf582a964989a. START 4954668 bytes; VM 1391448 bytes; ELF effa889f894d6b098cae80d8b74f8e3a1ff597aac387fc028dbe860101c930d2.

## Cambios
- P01 mantiene el umbral de ASCII corregido (paréntesis, letras omitidas).
- P02: en 08890078 se sustituye la comparación y el salto del bucle de dibujo por un trampolín permanente en 08d446a0. Reproduce comparación original y avance vertical de 19 px, pero limita las iteraciones a tres. No escribe fuera de las filas ni borra memoria desconocida. El banco narrativo y los scripts de diálogo están intactos. Auditoría de 49712 referencias al banco en 22891 secuencias consecutivas: ninguna superior a tres; esto no cubre todos los comandos mixtos. Evento 104, registro 928, tiene páginas de 3+1, 3 y 3 en las tres capturas afectadas. El evento 2002751 conserva la continuación de la guía, páginas 3283–3285 y 3286–3288. La hipótesis de fila residual se respalda por el bucle inclusivo, no se afirma reproducción exacta de las escenas 09–11.
- 18 etiquetas compactas con métrica RC12Y (presupuesto de ancho estimado a partir de las fotografías, no perfil certificado). IDs 74,114,115,117,147,148,159,172,380,474,770,780,781,793,811,991,996,1022. Ejemplos: Colección total 92 px, Registros 56, Personajes 65, Bonificaciones 87, Guía de lucha 78, Combo 39. Se conservan controles originales donde aplican. Arriba/Abajo se representan con flechas CP932. 
- 20 oficios internos y 16 externos adoptan 8 equivalencias compactas (<=19 bytes), propagadas en las cinco variantes DLC. El límite de copia exacto no está probado y no se declara ampliación del consumidor. Las versiones completas permanecen en el maestro; algunas abreviaturas requieren aprobación editorial.
- Se adapta la descripción de Mago calavera a ocho filas (251,292,283,271,291,254,285,255 px), con redacción más concisa y preservación de información. Se añaden seis entradas de banco de sistema, guardia 1624→1630, en hueco verificado vacío; ningún ID anterior cambia. Las otras 38 entradas también necesitan reflujo o ampliación del panel. 
- Se conserva el kerning RC12Y, la totalidad de recursos de imágenes y vídeos y el banco narrativo byte a byte. Se verificó aislamiento de todos los cambios de ISO.

## Casos de las 16 capturas
| N.º | Estado P02 |
|---|---|
| 01 | P01 probado aisladamente; oficio Solange variante compacta, pendiente de prueba NPC |
| 02 | Colección total: ancho estimado corregido, prueba visual pendiente |
| 03 | Interrogaciones pueden ser entradas aún no desbloqueadas; iconos/columnas pendientes |
| 04 | Título Registros y control de página compactados, prueba visual pendiente |
| 05 | Descripción de Mago calavera refluida en ocho líneas; otras 38 pendientes |
| 06 | Continuación intacta en banco; navegación pendiente |
| 07 | Cursor hospital pendiente de cotejo; no se altera arbitrariamente |
| 08 | Nombre de área compacto, prueba visual pendiente |
| 09–11 | Límite nativo de tres filas; escenas exactas no reproducidas |
| 12 | Tres opciones de combate compactadas, prueba visual pendiente |
| 13 | Alturas con flechas y potencia abreviada; verificar símbolos, cifras y descripción |
| 14 | P01 y Orden; comprobar colocación de iconos |
| 15 | Combo y ordinal compactos; P01; prueba del contador pendiente |
| 16 | Cabeceras de bonificación y premio compactadas; icono NEW pendiente |

## QA y recuperación
Instalador Go ejecutado desde ISO original exacta con y sin DLC; ambas salidas coinciden con la candidata independiente, y 18/18 DLC + PARAM.PBP coinciden con la reconstrucción independiente. 5 tests Go pasaron, 1 omitido por fixture local específico. PPSSPP 1.20.4: título, prólogo y primeros turnos del ritual evento 101 (Adell y Mamá), sin coincidencias de marcadores de errores de memoria/ejecución en log de ese tramo; audio dummy. No se han comprobado todos los contextos ni Windows real.
Blobs de código verificados idénticos: layout16.go 71b987d8afdb077f3d9cbe96b455cd340055eeb2, layout16_plan.json 75b3ef504c7267da1985e24dcf06f98b74f14962, punctuation16.go 88bf9ae9c6e47b21bc94808c7bc95ace2888cc50, engine.go 776ee2dfa20a20d0b126b06a4b31edcc256de665, main_windows.go f8c4ce0bed9b6431f1d07ee6febe64ede5ed1650. Los planes P02 son texto y están en GitHub. Los binarios históricos y planes RC13A/B siguen requeridos desde los respaldos locales, no están completos en GitHub.
EXE 28065792 B SHA256 83dda60480b50f117f42a2f8bb62eac5adb65cdb9c12378b79ab04976611235a.
Respaldo acumulativo 28612538 B SHA256 9179797d91be9faa38a3c458944a477d73f2c150b9560a37be2560d98657d884.
Delta y fuentes P02 20910 B SHA256 1b5c44ad6e3bf5b3a601b6bf22bd86ec6780ae44ac5230aab13d0e6f54c4d024.
runtime_certified=false; release_allowed=false. No se fusiona la rama canónica.
