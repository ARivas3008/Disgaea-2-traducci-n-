# RC13D-P17B FULL — restauración acumulativa de DLC y fuentes

Se sustituye el instalador P17B de 12 307 456 B (solo ISO) por uno de 31 382 016 B. Conserva los 73 recursos de P15Z exactos: 70 D2DP1 gzip, 2 planes JSON gzip y overlay_manifest.json. Los 88 recursos de la nueva compilación fueron localizados byte por byte dentro del PE Windows. No se cambia la ISO candidata P17B.

## Funcionalidad recuperada
- ISO desde JP original: motor P17B sin cambios, 22 capas, 71 deltas de capa más base. Prueba de instalación Linux completa: PASS, salida exacta SHA-256 5f9f9907ceca671ee4d06b6a6cff3911e06b0a85d007750faef04c97276c421c, 862769152 B.
- DLC japonés: 18 EDAT y PARAM.PBP original (SHA 84f9786496dd920b45c68d8b09be96bfaa4886a768193ee38e6272319dbf60d6), recuperados a nivel P14 histórico, el mismo que P15Z. No se afirma actualización de DLC a P17B.
- Cadena por variante: delta DLC, delta de fuente, plan system13, plan bank14. Se usa algoritmo LZS no solapado V93-S02, portado a Go, comprobando hashes de entrada/salida de cada miembro, START y EDAT y descompresión de verificación. Reconstrucción independiente Python/C++ y ejecución Go Linux coinciden con los cinco hashes finales históricos.
- Los 18 originales se validan antes de escribir salidas; se crea carpeta nueva, nunca se reemplaza la original. PARAM.PBP se copia intacto. Rechazo de destino existente y DLC incompleto comprobado; no se creó carpeta de salida en la prueba incompleta. Originales EDAT intactos.
- Interfaz Windows nativa: selector ISO, selector PARAM.PBP japonés y selector de carpeta padre para generar ULJS00183. Modos ISO, ISO + DLC y solo DLC. Cross-build Windows amd64 CGO_ENABLED=0 correcto; interfaz no ejecutada en Windows. Se preserva font_base.d2p.gz como recurso histórico; el juego base ya incorpora sus correcciones en la cadena ISO verificada.

| Variante | Archivos | SHA-256 final P14 |
|---|---:|---|
| 00–04 | 5 | b4738a9a207d37552c70e11a6f891e63a6e084d030fb2b3c76e95a93e421eecc |
| 05–08 | 4 | 7b1515ae39c7c847a75c5b0da6255d0d7913f6a29034cd261eb6f192557bffbe |
| 09–12 | 4 | e6d29cf68bbb5b93d167c183846a850035c78b7d58c70759b2e0537b0cb0bb0d |
| 13–16 | 4 | 4f2aa238f8e065199cca880fef89a194f3921431f6784d0d27a6e10e109894b1 |
| 17 | 1 | 2a36ebf850cd13256076ebb39160132bd4af70c6728ac9e233241703250d139b |

## Identidad de distribución
EXE Disgaea2_RC13D_P17B_FULL_Parcheador_Acumulativo_Experimental.exe: 31382016 B, SHA-256 ed7ace601f67c15b91097d094e4256be25a56879a1a040320e487a2967ec3f68.
ZIP Disgaea2_RC13D_P17B_FULL_Fuentes_y_deltas.zip: 29059985 B, SHA-256 d21f8628ab017b83f902f3c3c1a3569861451e081c441fce6ed307e1f3cee0b9. Prueba CRC ZIP completa PASS.
Fuentes publicadas exactas según blobs Git: dlc.go 86316e7533bbd70743aadd0f8087108498a217fd; main_windows.go c7dab50373201b011a5fc46f354f6519f30d8c48; main_linux.go 3f50fcd18628689f51c94dfdd8599a7e32ba4e56. engine.go anterior ab4bae0d394fc0724408662cb4cf9bebf13f2e89. Generador prepare_full.py recupera assets desde EXE P15Z y ZIP P17B auténticos y copia engine.go/go.mod de la carpeta anterior; no se ha ejecutado nuevamente la copia remota del generador. Para compilación exacta se entrega ZIP de fuentes y assets usados, no se incluyen ISO/EDAT completos.

## Límites
No se ha ejecutado el EXE en Windows, ni probado DLC, NPC o Asamblea en partida real de PPSSPP. No se afirma integración de recursos gráficos paralelos ajenos a la cadena P15Z–P17B. No es release certificada. El conector GitHub no ha transferido los dos binarios locales grandes; se entregaron en la conversación, y se versionaron las fuentes nuevas, generador y este informe en rc12u-espaciado-nativo. Los 73 recursos recuperados están íntegros dentro de la distribución, no todos publicados individualmente en GitHub.
