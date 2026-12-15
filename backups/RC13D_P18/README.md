# RC13D-P18 — aviso DLC y menú de campamento
Candidata sobre P17B FULL. Corrección localizada; no modifica textos, DLC, fuentes ni recursos gráficos.
```asm
.set noreorder
.set noat
.text
.globl aviso_measure
aviso_measure:
 lw $t0,0x2c($sp)
 lui $t1,0x0891
 ori $t2,$t1,0x55b0
 beq $t0,$t2,proportional
 ori $t2,$t1,0x55f0
 beq $t0,$t2,proportional
 ori $t2,$t1,0x56e4
 beq $t0,$t2,proportional
 nop
 j 0x089123a0
 nop
proportional:
 j 0x089215f0
 nop
```
El constructor 088f217c mide con 089123a0 en 088f2210; el aviso 089153e4 construye tres tipos de cartel mediante llamadas con retorno 089155b0/089155f0/089156e4. Se selecciona medidor proporcional solo para esos tres retornos; otros conservan comportamiento original. DB1080–1090 (se conserva íntegramente). Menú de campamento: 08949f40..0894a29c; ancho 121->180, x340->281, x de texto 348->289, cursor x340->281. Borde derecho x461 conservado, cuadro HL intacto. DB117 base Guía de lucha (78 px) y DLC P14 Conocimientos de combate (156 px), ambos caben en ancho interior 164 px. No se altera texto. Medidas offline, no certificación visual.
