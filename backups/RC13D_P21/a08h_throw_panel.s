
.set noreorder
.set noat
.text
.globl throw_panel
throw_panel:
 addiu $sp,$sp,-128
 sw $ra,124($sp)
 sw $s0,120($sp)
 sw $s1,116($sp)
 sw $s2,112($sp)
 sw $s3,108($sp)
 sw $s4,104($sp)
 sw $s5,100($sp)
 sw $s6,96($sp)
 sw $s7,92($sp)
 addiu $s6,$sp,16
 addiu $s7,$sp,0xab4
 jal 0x08912158
 li $a0,0x306
 move $a0,$s6
 move $a1,$v0
 jal 0x08811304
 lh $a2,0x2c0($s3)
 # s3 here is original caller s3 ($19), not yet repurposed
 jal 0x08912158
 li $a0,0x95
 move $a0,$s7
 move $a1,$v0
 lh $t0,0x2c0($s3)
 sll $a2,$t0,1
 addu $a2,$a2,$t0
 jal 0x08811304
 addiu $a2,$a2,17
 jal 0x08912158
 li $a0,28
 move $s0,$v0
 jal 0x08912158
 li $a0,29
 move $s1,$v0
 jal 0x08912280
 move $a0,$s0
 move $s2,$v0
 jal 0x08912280
 move $a0,$s1
 sltu $t0,$s2,$v0
 beqz $t0,label_max
 nop
 move $s2,$v0
label_max:
 bal value_width
 move $a0,$s6
 move $s3,$v0
 bal value_width
 move $a0,$s7
 sltu $t0,$s3,$v0
 beqz $t0,value_max
 nop
 move $s3,$v0
value_max:
 addu $s5,$s2,$s3
 addiu $s5,$s5,4
 addiu $a3,$s5,12
 li $s4,461
 subu $s4,$s4,$a3
 move $a0,$s4
 li $a1,49
 li $a2,0xbef8
 li $t0,40
 jal 0x088a734c
 li $t1,8
 addiu $a0,$s4,6
 li $a1,54
 li $a2,0xc7a7
 move $a3,$s5
 lui $t0,0x08c5
 addiu $t0,$t0,0x5bd0
 move $t1,$s0
 jal 0x08d46664
 move $t2,$s6
 addiu $a0,$s4,6
 li $a1,71
 li $a2,0xc7a7
 move $a3,$s5
 lui $t0,0x08c5
 addiu $t0,$t0,0x5bd0
 move $t1,$s1
 jal 0x08d46664
 move $t2,$s7
 lw $ra,124($sp)
 lw $s0,120($sp)
 lw $s1,116($sp)
 lw $s2,112($sp)
 lw $s3,108($sp)
 lw $s4,104($sp)
 lw $s5,100($sp)
 lw $s6,96($sp)
 lw $s7,92($sp)
 j 0x088b4b58
 addiu $sp,$sp,128
value_width:
 addiu $sp,$sp,-32
 sw $ra,28($sp)
 sw $a0,24($sp)
 jal 0x08912280
 nop
 lw $t0,24($sp)
digits:
 lbu $t1,0($t0)
 beqz $t1,done
 addiu $t0,$t0,1
 addiu $t1,$t1,-48
 sltiu $t2,$t1,10
 beqz $t2,digits
 addiu $t1,$t1,-1
 bnel $t1,$zero,digits
 addiu $v0,$v0,7
 b digits
 addiu $v0,$v0,10
done:
 lw $ra,28($sp)
 jr $ra
 addiu $sp,$sp,32
