
.set noreorder
.set noat
.text
.globl layout
layout:
 addiu $sp,$sp,-64
 sw $ra,60($sp)
 sw $s0,56($sp)
 sw $s1,52($sp)
 sw $s2,48($sp)
 sw $s3,44($sp)
 sw $s4,40($sp)
 sw $s5,36($sp)
 sw $s6,32($sp)
 sw $s7,28($sp)
 move $s0,$a0
 move $s1,$a1
 move $s2,$a2
 move $s7,$a0
 move $s4,$zero
 # Match only a quoted bank token in this consumer.
 lhu $t0,0($s0)
 li $t1,0x56f0
 bne $t0,$t1,direct
 nop
 lhu $t0,2($s0)
 li $t1,0x407e
 bne $t0,$t1,direct
 nop
 lhu $t0,8($s0)
 li $t1,0x7e40
 bne $t0,$t1,direct
 nop
 lhu $t0,10($s0)
 li $t1,0x57f0
 bne $t0,$t1,direct
 nop
 lw $t0,4($s0)
 la $t1,marker_table
 li $t2,87
find_marker:
 lw $t3,0($t1)
 beq $t0,$t3,found_marker
 nop
 addiu $t2,$t2,-1
 bnez $t2,find_marker
 addiu $t1,$t1,8
 b direct
 nop
found_marker:
 lbu $t2,12($s0)
 beqz $t2,normal_marker
 lhu $s3,4($t1)
 # Only the known native appended status is eligible.
 la $t3,suffix_bytes
 addiu $t4,$s0,12
check_suffix:
 lbu $t5,0($t3)
 lbu $t6,0($t4)
 bne $t5,$t6,direct
 nop
 addiu $t3,$t3,1
 bnez $t5,check_suffix
 addiu $t4,$t4,1
 lhu $t2,6($t1)
 sltiu $t3,$t2,465
 bnez $t3,suffix_fits
 nop
 # The complete quoted token and suffix must not exceed 480 px.
 # Two long titles already require two title rows; append a third.
 # Share split logic with plain titles.
 la $s0,suffix_bytes+1
 b split_long
 nop
suffix_fits:
 b measured
 move $s3,$t2
normal_marker:
 move $s0,$zero
split_long:
 li $t1,0x39313631
 beq $t0,$t1,split1619
 nop
 li $t1,0x31323631
 beq $t0,$t1,split1621
 nop
 beqz $s0,measured3
 nop
 # Six remaining overflow IDs: preserve complete quoted marker.
 la $t1,overflow_table
 li $t2,6
find_overflow:
 lw $t3,4($t1)
 beq $t0,$t3,overflow_found
 nop
 addiu $t2,$t2,-1
 bnez $t2,find_overflow
 addiu $t1,$t1,16
 # This should be unreachable for the pinned table; retain original input.
 b measured
 nop
overflow_found:
 move $s7,$t1
 b measured
 move $s4,$s0
split1619:
 la $s7,line1619a
 la $s4,line1619b
 b measured3
 li $s3,267
split1621:
 la $s7,line1621a
 la $s4,line1621b
 b measured3
 li $s3,291
direct:
 # Existing native proportional measuring routine, no global changes.
 jal 0x089215f0
 move $a0,$s0
 move $s3,$v0
measured:
 move $s0,$zero
measured3:
 addiu $s3,$s3,16
 li $t0,196
 slt $t1,$s3,$t0
 beqz $t1,min_done
 nop
 move $s3,$t0
min_done:
 # Existing secondary row DB719 is wider than the original minimum.
 beqz $s1,width_done
 nop
 beqz $s2,width_done
 nop
 lui $t0,0x08d3
 lb $t1,0x2bac($t0)
 bnez $t1,width_done
 nop
 lui $t0,0x08bb
 lb $t1,0x78b5($t0)
 bnez $t1,width_done
 nop
 li $t0,306
 slt $t1,$s3,$t0
 beqz $t1,width_done
 nop
 move $s3,$t0
width_done:
 li $t0,480
 subu $t0,$t0,$s3
 sra $s5,$t0,1
 li $s6,58
 li $t0,40
 beqz $s4,frame
 nop
 addiu $s6,$s6,17
 addiu $t0,$t0,17
 beqz $s0,frame
 nop
 addiu $s6,$s6,17
 addiu $t0,$t0,17
frame:
 move $a0,$s5
 li $a1,58
 li $a2,0xbef8
 move $a3,$s3
 jal 0x088a734c
 li $t1,8
 addiu $a0,$s5,8
 li $a1,63
 li $a2,0xc7a7
 lui $a3,0x0897
 ori $a3,$a3,0x3fa4
 move $t0,$s7
 li $t1,8
 move $t2,$zero
 lui $t3,0x3f80
 mtc1 $t3,$f12
 jal 0x088a84e0
 mtc1 $t3,$f13
 beqz $s4,done
 li $s7,80
draw_extra:
 addiu $a0,$s5,8
 move $a1,$s7
 li $a2,0xc7a7
 lui $a3,0x0897
 ori $a3,$a3,0x3fa4
 move $t0,$s4
 li $t1,8
 move $t2,$zero
 lui $t3,0x3f80
 mtc1 $t3,$f12
 jal 0x088a84e0
 mtc1 $t3,$f13
 move $s4,$s0
 move $s0,$zero
 bnez $s4,draw_extra
 addiu $s7,$s7,17
done:
 move $v0,$s3
 move $v1,$s6
 lw $s7,28($sp)
 lw $s6,32($sp)
 lw $s5,36($sp)
 lw $s4,40($sp)
 lw $s3,44($sp)
 lw $s2,48($sp)
 lw $s1,52($sp)
 lw $s0,56($sp)
 lw $ra,60($sp)
 jr $ra
 addiu $sp,$sp,64
.align 2
marker_table:
 .word 0x36383031
 .2byte 219,360
 .word 0x37383031
 .2byte 255,396
 .word 0x38383031
 .2byte 224,365
 .word 0x39383031
 .2byte 254,395
 .word 0x31393031
 .2byte 267,408
 .word 0x33393031
 .2byte 225,366
 .word 0x35393031
 .2byte 259,400
 .word 0x38393031
 .2byte 218,359
 .word 0x30303131
 .2byte 252,393
 .word 0x32303131
 .2byte 222,363
 .word 0x33303131
 .2byte 205,346
 .word 0x34303131
 .2byte 272,413
 .word 0x35303131
 .2byte 204,345
 .word 0x36303131
 .2byte 241,382
 .word 0x37303131
 .2byte 226,367
 .word 0x38303131
 .2byte 208,349
 .word 0x30313131
 .2byte 214,355
 .word 0x31313131
 .2byte 230,371
 .word 0x32313131
 .2byte 214,355
 .word 0x33313131
 .2byte 249,390
 .word 0x34313131
 .2byte 229,370
 .word 0x35313131
 .2byte 214,355
 .word 0x36313131
 .2byte 219,360
 .word 0x37313131
 .2byte 204,345
 .word 0x39313131
 .2byte 229,370
 .word 0x32323131
 .2byte 193,334
 .word 0x33323131
 .2byte 271,412
 .word 0x34323131
 .2byte 291,432
 .word 0x36323131
 .2byte 324,465
 .word 0x38323131
 .2byte 219,360
 .word 0x39323131
 .2byte 323,464
 .word 0x31333131
 .2byte 267,408
 .word 0x32333131
 .2byte 214,355
 .word 0x33333131
 .2byte 345,486
 .word 0x35333131
 .2byte 264,405
 .word 0x36333131
 .2byte 260,401
 .word 0x37333131
 .2byte 264,405
 .word 0x38333131
 .2byte 227,368
 .word 0x30343131
 .2byte 195,336
 .word 0x31343131
 .2byte 262,403
 .word 0x33343131
 .2byte 240,381
 .word 0x34343131
 .2byte 284,425
 .word 0x36343131
 .2byte 284,425
 .word 0x38343131
 .2byte 290,431
 .word 0x30353131
 .2byte 292,433
 .word 0x32353131
 .2byte 287,428
 .word 0x34353131
 .2byte 291,432
 .word 0x36353131
 .2byte 287,428
 .word 0x38353131
 .2byte 292,433
 .word 0x30363131
 .2byte 234,375
 .word 0x32363131
 .2byte 234,375
 .word 0x34363131
 .2byte 240,381
 .word 0x36363131
 .2byte 242,383
 .word 0x38363131
 .2byte 237,378
 .word 0x30373131
 .2byte 241,382
 .word 0x32373131
 .2byte 237,378
 .word 0x34373131
 .2byte 242,383
 .word 0x36373131
 .2byte 255,396
 .word 0x37373131
 .2byte 286,427
 .word 0x38373131
 .2byte 239,380
 .word 0x39373131
 .2byte 225,366
 .word 0x30383131
 .2byte 264,405
 .word 0x30383531
 .2byte 380,521
 .word 0x32383531
 .2byte 434,575
 .word 0x33383531
 .2byte 300,441
 .word 0x37383531
 .2byte 295,436
 .word 0x39383531
 .2byte 330,471
 .word 0x30393531
 .2byte 304,445
 .word 0x31393531
 .2byte 329,470
 .word 0x32393531
 .2byte 313,454
 .word 0x33393531
 .2byte 316,457
 .word 0x34393531
 .2byte 316,457
 .word 0x35393531
 .2byte 316,457
 .word 0x36393531
 .2byte 316,457
 .word 0x37393531
 .2byte 316,457
 .word 0x38393531
 .2byte 316,457
 .word 0x39393531
 .2byte 316,457
 .word 0x30303631
 .2byte 316,457
 .word 0x31303631
 .2byte 321,462
 .word 0x32303631
 .2byte 313,454
 .word 0x39303631
 .2byte 287,428
 .word 0x32313631
 .2byte 289,430
 .word 0x34313631
 .2byte 283,424
 .word 0x37313631
 .2byte 320,461
 .word 0x39313631
 .2byte 491,632
 .word 0x31323631
 .2byte 516,657
 .word 0x32323631
 .2byte 297,438
suffix_bytes:
 .byte 32,104,97,32,115,105,100,111,32,97,112,114,111,98,97,100,97,44,32,112,101,114,111,129,64,0
line1619a:
 .byte 240,86,83,111,108,105,99,105,116,111,32,97,112,111,121,111,32,112,97,114,97,32,108,97,32,111,102,105,99,105,110,97,32,100,101,32,99,111,109,112,105,108,97,99,105,240,67,110,0
line1619b:
 .byte 100,101,32,108,97,32,112,111,108,105,99,240,66,97,32,109,101,116,114,111,112,111,108,105,116,97,110,97,32,40,75,97,103,111,109,101,41,240,87,0
line1621a:
 .byte 240,86,83,111,108,105,99,105,116,111,32,109,240,64,115,32,97,112,111,121,111,32,112,97,114,97,32,108,97,32,111,102,105,99,105,110,97,32,100,101,0
line1621b:
 .byte 99,111,109,112,105,108,97,99,105,240,67,110,32,100,101,32,108,97,32,112,111,108,105,99,240,66,97,32,109,101,116,114,111,112,111,108,105,116,97,110,97,32,40,75,97,103,111,109,101,41,240,87,0

.align 2
overflow_table:
quoted_1126:
 .byte 240,86,126,64,49,49,50,54,64,126,240,87,0,0,0,0
quoted_1133:
 .byte 240,86,126,64,49,49,51,51,64,126,240,87,0,0,0,0
quoted_1580:
 .byte 240,86,126,64,49,53,56,48,64,126,240,87,0,0,0,0
quoted_1582:
 .byte 240,86,126,64,49,53,56,50,64,126,240,87,0,0,0,0
quoted_1589:
 .byte 240,86,126,64,49,53,56,57,64,126,240,87,0,0,0,0
quoted_1591:
 .byte 240,86,126,64,49,53,57,49,64,126,240,87,0,0,0,0
