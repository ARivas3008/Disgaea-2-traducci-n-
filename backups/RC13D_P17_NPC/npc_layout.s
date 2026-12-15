
.set noreorder
.set noat
.text
.globl npc_title_a
.globl npc_title_b
npc_title_a:
 b common
 li $t3,0
npc_title_b:
 li $t3,1
common:
 addiu $sp,$sp,-64
 sw $ra,60($sp)
 sw $a0,0($sp)
 sw $a1,4($sp)
 sw $a2,8($sp)
 sw $a3,12($sp)
 sw $t0,16($sp)
 sw $t1,20($sp)
 sw $t2,24($sp)
 sw $t3,28($sp)
 swc1 $f12,32($sp)
 swc1 $f13,36($sp)
 jal title_width
 move $a0,$t0
 sw $v0,40($sp)
 lw $t3,28($sp)
 bnez $t3,right_panel
 nop
 # Left detail panel: name is rendered at x27, y17 from s1+4.
 jal title_width
 addiu $a0,$s1,4
 lw $t0,40($sp)
 li $t1,321
 subu $t1,$t1,$t0
 addiu $t2,$v0,35
 sltu $t3,$t1,$t2
 bnez $t3,separate_row
 nop
 sw $t1,0($sp)
 b restore
 nop
separate_row:
 li $t1,27
 sw $t1,0($sp)
 li $t1,68
 b restore
 sw $t1,4($sp)
right_panel:
 # Preserve x314 whenever possible; otherwise extend left into reserved row.
 li $t1,464
 subu $t1,$t1,$v0
 slti $t2,$t1,314
 beqz $t2,restore
 nop
 sw $t1,0($sp)
restore:
 lw $ra,60($sp)
 lw $a0,0($sp)
 lw $a1,4($sp)
 lw $a2,8($sp)
 lw $a3,12($sp)
 lw $t0,16($sp)
 lw $t1,20($sp)
 lw $t2,24($sp)
 lwc1 $f12,32($sp)
 lwc1 $f13,36($sp)
 j 0x088a84e0
 addiu $sp,$sp,64

# exact eight-byte marker + NUL; never read beyond NUL while testing
title_width:
 lbu $t0,0($a0)
 li $t1,0x7e
 bne $t0,$t1,direct
 nop
 lbu $t0,1($a0)
 li $t1,0x40
 bne $t0,$t1,direct
 nop
 addiu $t0,$a0,2
 li $t1,4
 move $t2,$zero
digit:
 lbu $t3,0($t0)
 addiu $t3,$t3,-48
 sltiu $t4,$t3,10
 beqz $t4,direct
 nop
 sll $t4,$t2,3
 sll $t2,$t2,1
 addu $t2,$t2,$t4
 addu $t2,$t2,$t3
 addiu $t1,$t1,-1
 bnez $t1,digit
 addiu $t0,$t0,1
 lbu $t3,6($a0)
 li $t1,0x40
 bne $t3,$t1,direct
 nop
 lbu $t3,7($a0)
 li $t1,0x7e
 bne $t3,$t1,direct
 nop
 lbu $t3,8($a0)
 bnez $t3,direct
 nop
 la $t0,widths
 li $t1,36
lookup:
 lhu $t3,0($t0)
 beq $t2,$t3,found
 nop
 addiu $t1,$t1,-1
 bnez $t1,lookup
 addiu $t0,$t0,4
direct:
 j 0x089215f0
 nop
found:
 jr $ra
 lhu $v0,2($t0)
.align 2
widths:
 .2byte 1,160
 .2byte 2,216
 .2byte 3,162
 .2byte 4,163
 .2byte 5,129
 .2byte 8,168
 .2byte 9,155
 .2byte 10,151
 .2byte 11,182
 .2byte 12,180
 .2byte 13,238
 .2byte 14,144
 .2byte 15,168
 .2byte 16,141
 .2byte 17,145
 .2byte 18,203
 .2byte 19,189
 .2byte 20,155
 .2byte 21,147
 .2byte 22,165
 .2byte 23,154
 .2byte 24,147
 .2byte 25,166
 .2byte 26,138
 .2byte 29,173
 .2byte 30,229
 .2byte 32,150
 .2byte 1630,123
 .2byte 1631,145
 .2byte 1632,138
 .2byte 1633,152
 .2byte 1634,145
 .2byte 1635,149
 .2byte 1636,138
 .2byte 1637,138
 .2byte 1638,134
