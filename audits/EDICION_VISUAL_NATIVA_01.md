# Lote visual 01 — edición nativa ULJS00183

Se han editado los recursos binarios de la copia japonesa verificada (disco 1.02, 854360064 bytes). No se sustituye el guion editorial V90-P07.

- 17 portadas: bg110.txp a bg230.txp (incrementos de 10), bg810.txp a bg840.txp. Resolución 480x170; paletas y cabeceras originales.
- name.txp: 21 etiquetas editadas; ???? conservado, 256x256, 4 bits, paleta original.
- bg515.txp: ¡Felicidades!
- anm8312.dat: animaciones 6901 y 6902, 22 atlas 256x256 4bpp, 123 rectángulos editados en 20 atlas; 2 atlas solo de nombres propios conservados. Desentrelazado PSP por bloques de 16 bytes x 8 filas; round-trip original exacto; coordenadas de las regiones conservadas.
- Total: 20 recursos, 175505 bytes diferentes, sin alterar longitudes. En ANM se verificó que todos los píxeles fuera de las regiones editadas se conservan y que los bytes ajenos a los planos de textura no se alteran.

## QA
SHA-256 ISO original: afe3475c3754cf1fc4170798ee36213b4434d5c4c2e585b91e3917962a6ddc55
SHA-256 ISO con lote visual: b38b04abf4f77ce0d2dd9b767423e07b57a2164305328679d2bc7cae6f9325ce
Aplicación y reversión del delta XOR sobre copias: ambas terminan correctamente y con hash exacto. La ISO original permanece intacta.

Paquete local entregado: Disgaea2_Edicion_Visual_Nativa_01.zip, SHA-256 093343fdd2a3187b1d53cad488f3917f3f313936a78dee1a07f692822a2a5813. Contiene parche reversible, herramienta de aplicación, manifiesto por recurso, registro de rectángulos y previsualizaciones antes/después. No se publica la ROM ni los gráficos originales.

## Límites
La restauración del fondo de las portadas usa variantes originales e interpolación localizada donde no se conserva un fondo limpio. Pequeñas irregularidades posibles, especialmente en las portadas Axel. Tipografía aproximada, no idéntica. La variante 魔王ゼノソ se tradujo provisionalmente como Rey demonio Zenoso para mantener la diferencia frente a ゼノン. Los rótulos ingleses presentes en el binario japonés de créditos son la fuente de los cargos; se preservan nombres personales, compañías y títulos musicales. No se ha probado el renderizado por el motor. Quedan pendientes otros gráficos, DLC, subtítulos y consolidación del parche narrativo/sistema. No se ejecutó betatesting.
