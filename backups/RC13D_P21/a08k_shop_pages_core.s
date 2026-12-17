
.set noreorder
.set noat
.text
.globl shop_input
shop_input:
 addiu $sp,$sp,-64
 sw $ra,60($sp)
 sw $a0,16($sp)
 sw $a1,20($sp)
 sw $a2,24($sp)
 sw $a3,28($sp)
 sw $t0,32($sp)
 addu $t1,$a0,$a1
 sw $t1,36($sp)
 sltu $t2,$t1,$a2
 beqz $t2,clear
 nop
 sll $t2,$t1,5
 subu $t2,$t2,$t1
 subu $t2,$t2,$t1
 subu $t2,$t2,$t1
 sll $t2,$t2,3
 li $t3,0x08cd3088
 addu $t2,$t2,$t3
 jal 0x088f3668
 lh $a0,0x88($t2)
 beqz $v0,clear
 nop
 bal find_marker
 addiu $t0,$v0,0x15
 beqz $v0,clear
 nop
 la $t2,shop_state
 lw $t1,36($sp)
 lw $t3,0($t2)
 bne $t1,$t3,new_item
 lw $t3,4($t2)
 beq $v0,$t3,check_input
 nop
new_item:
 sw $t1,0($t2)
 sw $v0,4($t2)
 sw $zero,8($t2)
check_input:
 li $t3,0x089ddb88
 lbu $t4,0($t3)
 bnez $t4,normal
 nop
 li $t3,0x089dda94
 lhu $t4,0($t3)
 andi $t4,$t4,0x300
 beqz $t4,released
 lw $t5,12($t2)
 bnez $t5,freeze
 nop
 li $t5,0x300
 bne $t4,$t5,normal
 nop
 li $t5,1
 sw $t5,12($t2)
 lw $t5,8($t2)
 xori $t5,$t5,1
 sw $t5,8($t2)
freeze:
 li $t3,0x089ddb70
 lw $t4,16($sp)
 lw $t5,20($sp)
 sw $t4,0($t3)
 sw $t5,4($t3)
 b finish
 nop
released:
 sw $zero,12($t2)
 b normal
 nop
clear:
 la $t2,shop_state
 sw $zero,4($t2)
 sw $zero,8($t2)
 sw $zero,12($t2)
normal:
 jal 0x08912724
 li $a0,12
 li $t3,2
 beq $v0,$t3,reset_page
 nop
 jal 0x08912724
 li $a0,13
 li $t3,2
 beq $v0,$t3,reset_page
 nop
 jal 0x08912724
 li $a0,14
 li $t3,2
 bne $v0,$t3,nav
 nop
reset_page:
 la $t2,shop_state
 sw $zero,8($t2)
nav:
 lw $a0,16($sp)
 lw $a1,20($sp)
 lw $a2,24($sp)
 lw $a3,28($sp)
 jal 0x08852c60
 lw $t0,32($sp)
finish:
 lw $ra,60($sp)
 jr $ra
 addiu $sp,$sp,64

.globl shop_render
shop_render:
 lw $t3,0x1c($sp)
 li $t4,0x08919698
 bne $t3,$t4,fallback
 nop
 li $t3,0x08d2a7c4
 lh $t3,0($t3)
 bnez $t3,fallback
 nop
 move $t9,$ra
 bal find_marker
 nop
 move $ra,$t9
 beqz $v0,fallback
 nop
 la $t3,shop_state
 lw $t4,4($t3)
 bne $v0,$t4,first_page
 nop
 li $t4,0x08d2a7cc
 lh $t5,0($t4)
 lh $t6,2($t4)
 addu $t5,$t5,$t6
 lw $t6,0($t3)
 bne $t5,$t6,first_page
 nop
 lw $t4,8($t3)
 beqz $t4,first_page
 nop
 lw $t0,8($v0)
 b draw
 nop
first_page:
 lw $t0,4($v0)
draw:
 j 0x088a84e0
 nop
fallback:
 j 0x08d46860
 nop

find_marker:
 lbu $t3,0($t0)
 li $t4,126
 bne $t3,$t4,miss
 nop
 lbu $t3,1($t0)
 li $t4,64
 bne $t3,$t4,miss
 nop
 addiu $t3,$t0,2
 li $t4,4
 move $t5,$zero
parse_digit:
 lbu $t6,0($t3)
 addiu $t6,$t6,-48
 sltiu $t7,$t6,10
 beqz $t7,miss
 nop
 sll $t7,$t5,3
 sll $t5,$t5,1
 addu $t5,$t5,$t7
 addu $t5,$t5,$t6
 addiu $t4,$t4,-1
 bnez $t4,parse_digit
 addiu $t3,$t3,1
 lbu $t6,0($t3)
 li $t4,64
 bne $t6,$t4,miss
 nop
 lbu $t6,1($t3)
 li $t4,126
 bne $t6,$t4,miss
 nop
 lbu $t6,2($t3)
 bnez $t6,miss
 nop
 la $v0,page_table
 li $t4,98
lookup:
 lw $t6,0($v0)
 beq $t6,$t5,hit
 nop
 addiu $t4,$t4,-1
 bnez $t4,lookup
 addiu $v0,$v0,12
miss:
 move $v0,$zero
hit:
 jr $ra
 nop
.align 2
shop_state:
 .word -1,0,0,0
page_table:
