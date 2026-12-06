.code16
.text
    cld
    mov %dl, drive
    mov $0x3fb, %dx
    mov $0x80, %al
    out %al, %dx
    mov $0x3f8, %dx
    mov $1, %al
    out %al, %dx
    inc %dx
    xor %al, %al
    out %al, %dx
    mov $0x3fb, %dx
    mov $3, %al
    out %al, %dx
    mov $ready, %si
    call puts
poll:
    mov $0x3fd, %dx
    in %dx, %al
    test $1, %al
    jz poll
    mov $0x3f8, %dx
    in %dx, %al
    cmp $'p', %al
    je ping
    cmp $'l', %al
    je list
    jmp poll
ping:
    mov $pong, %si
    call puts
    jmp poll
list:
    # LBA 20 is head 1, sector 3 on this FAT12 BPB (2 reserved + 18 FAT).
    mov $0x8200, %bx
    mov $0x0201, %ax
    mov $3, %cx
    mov drive, %dl
    mov $1, %dh
    int $0x13
    jc poll
    mov $0x8200, %bx
next:
    cmp $0x8400, %bx
    jae poll
    cmpb $0, (%bx)
    je poll
    testb $8, 11(%bx)
    jnz skip
    mov %bx, %si
    mov $11, %cx
name:
    lodsb
    call putc
    loop name
    mov $newline, %si
    call puts
skip:
    add $32, %bx
    jmp next
puts:
    lodsb
    test %al, %al
    jz done
    call putc
    jmp puts
done:
    ret
putc:
    push %ax
    mov $0x3fd, %dx
wait:
    in %dx, %al
    test $0x20, %al
    jz wait
    pop %ax
    mov $0x3f8, %dx
    out %al, %dx
    ret
drive: .byte 0
ready: .asciz "GENESIS CONSOLE READY\r\n"
pong: .asciz "GENESIS PONG\r\n"
newline: .asciz "\r\n"
