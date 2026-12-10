# RC13A — Primera reinserción masiva de sistema
Base acumulativa RC12Y aprobada. Prioridad: eliminar japonés de todos los textos no gráficos. Candidata parcial, release_allowed=false.
## Resultado
Auditoría de las 17 tablas del maestro histórico: 5973 registros; japonés detectado por kana/kanji 5600 → 1666 (3934 menos). La tabla InProgramTxtDB.dat conserva 1105 entradas, 1036 → 0 con japonés; se conservaron las 30 entradas anteriores y sus índices. Secuencia de prueba kana ID 258 localizada como abcdefghij. Se verificó el orden de los especificadores printf. Los signos nativos y marcadores no se confunden con japonés lingüístico.
| Recurso | Antes | Después |
|---|---:|---:|
| HABIT.dat | 125 | 1 |
| char.dat | 810 | 44 |
| charhelp.dat | 431 | 187 |
| dungeon.dat | 218 | 145 |
| magic.dat | 739 | 337 |
| mitem.dat | 1215 | 481 |
| music.dat | 66 | 2 |
| THIEF.dat | 78 | 6 |
| WISH.dat | 160 | 96 |
| darksun1.dat | 122 | 32 |
| darksun2.dat | 59 | 26 |
| judgment.dat | 67 | 23 |
| pirate.dat | 18 | 0 |
| room.dat | 41 | 10 |
| senator.dat | 64 | 14 |
| zukan.dat | 351 | 262 |
| InProgramTxtDB.dat | 1036 | 0 |
Se preservan 220 campos previamente modificados. 1663 campos del maestro bloqueados por longitud; la cifra de 1666 es el recuento lingüístico real de los bytes resultantes, no sinónimo del recuento de desbordamientos. CHAR.DAT externo: 579 campos traducidos, 184 conservados, 13 todavía japoneses, 8 registros sin correspondencia inequívoca. DUNGEON.DAT externo: 54 traducidos, 111 japoneses. No se suman esas copias al inventario lógico. Narrativa, EBOOT, FontB RC12Y y demás recursos sin cambios fuera del alcance; no se certifica que todo texto restante esté inventariado.
## Prueba binaria y de instalación
- ISO original 854360064 bytes SHA-256 afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55.
- RC12Y 3d68f8baffcbefd58eb027012d8d6d669b7be971a3158e51ecd81dfb253d3bff.
- RC13A 862767104 bytes SHA-256 7ee39f9226fb95b032fbf3aa9690a4974e0502eb1363d4788453f61469963d41. Instalación completa local desde original, con y sin DLC, ambas salidas idénticas al diagnóstico independiente. Conservación de todos los bytes fuera de seis intervalos autorizados y directorio ISO verificado.
- START_JP 4979818 bytes, SHA 4f3d35c3ba19a5cb6e1350bf910b428ce03f5ecc9803de69c025d8ac46f77bae, margen 32776 bytes; START_VM 1402648 bytes SHA 57b98e90d639ec83124d6e24495dc46778d821795f6dd1c5bb771f2ce024142d, margen 6376 bytes. No se relocalizaron recursos.
- 18 DLC reconstruidos y comprobados contra diagnóstico independiente, cinco variantes: 00–04 7a48cf64e8ae5ff5731f76e5632ce84832de75159682c2e2b7f65c187e18cf41; 05–08 b9fc98a6a66849e9e16cdc2e6080e49c76ef1ac73c8875b524318598f4a3c898; 09–12 11777f0bf78ff23c2831066ceab506aefdb6c2c3ec3ad745e3d254c6fee7ac8b; 13–16 96f24c5d46e9e95451c35cccee04c44118383b3f004ac6029bddf8473876beb7; 17 39b021afba27e5672400d61195a35a169ef3123dcd9216540259024771c4b5a0. Los recursos FontB de las cinco variantes coincidían con las preimágenes RC12T, por eso se sincronizaron exactamente con RC12Y. Persisten desbordamientos y divergencias; no se probó activación DLC.
- PPSSPP 1.20.4 Linux: título, configuración, cursor A/B e inicio del prólogo. Cero coincidencias en los seis indicadores de error vigilados durante el segmento. Audio dummy. No se probó ventana NPC, pausa del pueblo ni inventario en ejecución; no se certifican los renderizadores restantes ni GUI Windows real.
## Recuperación
Fuentes de motor en patcher/rc12t/menus/system13.go, integración en engine.go. El paquete generado system13_plan.json.gz (JSON SHA fdb98ab98a93b4975ab511e1448ab9875ba2807d5bc0088f1fe7a0f80ced10f3; gzip SHA 6e50286040f9dee6c46dfc62b814fcc97b967c996ff82f521f3de880aeb00d6f) está en el respaldo local. La reconstrucción equivalente se publica en build_plan.py. El generador local de respaldo se ejecutó desde fuentes históricas y produjo exactamente ese gzip. La variante abreviada de GitHub exige la misma huella JSON; no se ha ejecutado por separado.
Desde el clon y con originales locales y resultados RC12Y:
```
python rom_hacking/v94_rc13a_system/build_plan.py . original.iso RC12Y.iso DLC_original DLC_RC12Y patcher/rc12t/menus/system13_plan.json.gz
```
El compilador Go Windows x64 usa el plan y los doce deltas previos incluidos en el respaldo; no requiere herramientas externas para el usuario final.
- EXE: Disgaea2_RC13A_Parcheador_Acumulativo.exe, 27711488 bytes SHA cf5d54705c08e6c966faa5bf0c50c5cfb8afc3f37fee3a63c224502a092666e4.
- ZIP: Disgaea2_RC13A_Respaldo_Acumulativo.zip, 28227964 bytes SHA 71b8585737f0ac31758deac9c396193f0bbf8a1aba8aa85e9c8d0a4c3187ba5d.
El ZIP y EXE binarios no se han subido al remoto: el conector no permite transferencia binaria local. No publicar ISO ni EDAT completos.
## Siguiente fase
Ampliación segura de capacidad textual (campos fijos y renderizadores que consumen sus estructuras); cotejar cada clave pendiente sin cortar descripciones ni degradar la traducción. Auditar recursos fuera del maestro y todos los textos dinámicos en juego base y DLC. Repetir pruebas de campaña e interfaces. No marcar cero japonés hasta completar esas pruebas.
