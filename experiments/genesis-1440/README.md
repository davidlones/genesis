# GENESIS-1440

Initial target: raw 1,474,560-byte BIOS-bootable floppy for a disposable x86 virtual machine.

Required outputs per attempt: generated source or byte stream, image hash, declared toolchain, model/checkpoint identity, prompt, sampling seed, resource budget, serial output, stage reached and failure reason. Keep sensitive artifacts locally; publish only sanitized summaries.

First implement positive and negative controls, then run matched baseline and fine-tuned trials. Network access is prohibited during strict image generation and may be enabled in the guest only after successful first boot. See the root specification for the acceptance ladder.
