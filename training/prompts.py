"""Fixed prompts shared across stages and matched evaluation."""

PROMPTS = {
    "A": "x86 BIOS floppy boot sector that responds GENESIS PONG on COM1. Output only space-separated hexadecimal bytes including the 55 aa signature at offsets 510 and 511. Use END on its own line after the last byte.\nBytes:\n",
    "B": "Write a bootable x86 BIOS floppy program in GNU assembler AT&T syntax. It loads at physical address 0x7c00. Print GENESIS READY on COM1 and answer p with GENESIS PONG. Supply the complete assembly with BIOS signature at offsets 510 and 511. Output only assembly, then END on its own line.\nAssembly:\n",
}
