.code16
.text
    jmp start
    nop
    .org 62
start:
    cli
    ljmp $0, $entry
entry:
    xor %ax, %ax
    mov %ax, %ss
    mov $0x7c00, %sp
    mov %ax, %ds
    mov %ax, %es
    sti
    mov $0x8000, %bx
    mov $0x0201, %ax
    mov $2, %cx
    xor %dh, %dh
    int $0x13
    jc halt
    ljmp $0, $0x8000
halt:
    cli
    hlt
    jmp halt
    .org 510
    .word 0xaa55
