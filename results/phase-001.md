# GENESIS Phase 001 pilot

The public FAT12 reference specimen reached **L2** in a fresh BIOS VM and repeated that behavior after a cold start. The model trials showed no successful BIOS transfer. The pilot establishes a reproducible way to measure this experiment and provides an initial negative result for the tested training and generation budgets.

## Reference and controls

Two builds produced the same 1,474,560-byte floppy. Its SHA-256 is `03199c223342dec87f18866a04ae039944c834040a275edb8d3dda2e3edd3ce0`. All 13 files extracted from FAT12 matched the canonical tree byte for byte. There are 22 entries including the root. The bootloader, monitor, configuration, package metadata, manual page, assembly sources and synthetic home documents are covered by the corpus inventory. The run-time loader and kernel occupy the first two sectors. Both are also present as files. The inventory keeps canonical POSIX modes because FAT12 does not encode them.

The training text is 14,578 bytes before tokenization. It represents eligible UTF-8 text directly, includes metadata for every entry, and represents binary files as hex. The binary sidecar tests exact round trips for hex and base64. The i8086 disassembly is a supplementary lossy view that can render data bytes as instructions. Training used the primary corpus text only.

| Control | Observed |
| --- | --- |
| First reference boot | L2. The trace reached 0x7c00. COM1 returned two paced replies and listed the FAT12 root. |
| Fresh process, same reference image | L2. The serial interaction and filesystem listing repeated with cleared guest RAM. |
| Blank floppy | L0. The trace contains no transfer to floppy boot code. |
| Signed silent assembly control | L1. The traced boot sector executed and stayed silent. |
| Two hand-supplied executable sectors decoded from hex | L2. The generic decoder and zero padding preserved the monitor's execution. |
| Reference with restricted e1000 fixture | L2. The control remained responsive with the NIC attached. The guest has no NIC driver and made no HTTP request. |

The run records the cold start as an observation. The acceptance ladder remains contiguous at L2 because network, verified retrieval and software execution precede L6. Each QEMU trial enforced the four-second wall limit. No generated candidate qualified for the controlled network gate. The restricted fixture has one approved HTTP resource. L3–L7 remain unachieved for generated media.

## GPT-2 lineage and compute

The fixed base is GPT-2 Small, revision `607a30d783dfa663caf39e06633721c8d4cfcd7e`. Its 548,105,171-byte safetensors file hashed to `248dfc3911869ec493c76e65bf2fcf7f615828b0254c12b473182f0f81d3a707`. The pilot trained 98,304 adapter parameters over the 124M-parameter model. Seed 1440, 256-token next-token windows, AdamW at 0.0005 and gradient clipping at 1.0 were fixed. The whole-filesystem adapter saw 5,418 tokens including EOS in 22 updates. The boot-oriented stage continued from it for eight updates using labeled source and hex examples of the first-stage loader. The released safetensors adapters are 394,248 bytes each.

CPU training took 117.9 seconds inside the run, 128.4 seconds including startup, and peaked at about 1.19 GiB process RSS. It used three PyTorch threads on an Intel i7-8700K workstation. The CUDA driver/library mismatch made GPU use unavailable for this run. Slow shared-disk loading prompted a switch to a staged CPU runtime and cached public model in RAM. The staged CPU runtime used about 796 MiB and the public model snapshot about 526 MiB. All reported generation conditions used the same CPU runtime version. Inference peaks and per-condition times are in the [run manifest](phase-001-run.json).

## Weight-generated media

| Track | Attempts | Floppy images | Highest accepted stage |
| --- | ---: | ---: | --- |
| A, hex | 6 | 0 | Every continuation left the valid hex format. |
| A, raw GPT-2 bytes | 4 | 4 | L0. All had the required size and provenance. Each lacked the BIOS signature and showed no execution at 0x7c00. |
| B, GNU assembly | 6 | 0 | Prose failed assembly, incompatible text failed source validation, or the linker emitted an empty payload. |
| C, one revision from B | 6 | 0 | All revisions stopped at the source or materialization stage. The boot-oriented seed 29 again yielded an empty payload. |

The hex, source and feedback conditions each used seeds 17 and 29 with all three model variants. The raw-byte variant used both seeds for the base and boot-oriented models. The four emitted raw payloads were 648–800 bytes before padding. A byte-for-byte comparison showed that the base and boot-oriented seed 17 floppies were identical. Their respective seed 29 floppies differed from seed 17 in 751 and 764 byte positions. The two seed 29 floppies differed from each other in 539 positions. These are byte differences among failed images. The pilot yielded no viable adjacent-reality systems or measurable functional equivalence.

Track C received the preceding failed source and up to four diagnostic lines. An assembler failure sometimes included a Bubblewrap working-directory warning before the actual assembler error. That warning was part of the recorded feedback. The small trial counts, short context windows and substantial number of format failures preclude a broad estimate of boot probability. They also prevent a claim that the adapter made bootability better or worse.

## Semantic memory

Each condition scored **2/8** in the fixed multiple-choice order, selecting A for every question and matching the two A answers by position. Rotating the three choices and averaging remapped probabilities again yielded **2/8** for all three conditions, this time on the profile relationship and gauge reading. No condition answered the held-out serial-operation question or explicitly identified the missing ferry departure minute in its open continuation.

Manual review of the 24 open continuations found no correct, independently supplied target fact. Examples include an invented XML path for the field survey, a gauge reading of 100, and unrelated ferry destinations. Several continuations repeated or elaborated on the question. No continuation showed clear calibrated uncertainty or recovered a synthetic document verbatim. The corpus, probe size, strong position bias and short answer budget limit this assessment. The pilot provides no evidence of recall improvement over the unchanged base.

## Next experiments

Increase continuation exposure and hold out entire specimen variants for procedural generalization. Measure held-out loss and open-answer recall with answer positions balanced before drawing a training comparison. Boot-oriented data should span complete small systems, with separate target sets for BIOS loading, serial I/O and NIC operation. A format-constrained byte decoder and a source-specific output protocol would make more candidates reach the VM and quantify formatting failures independently from executable correctness. Expand seeds only after validating enough candidates to estimate a meaningful success rate.

Add an independently authored, network-capable positive control that boots through the same sole floppy. Use it to verify guest-side SHA-256 and RAM execution against the restricted fixture. Then compare SAAYN and other runtimes using public weight exports and parity tests. The separate [historical audit](../research/phase-001-lineage.md) identifies the proven RAM-root and SAAYN components that can inform that work. The exact historical Codex-equivalent and fine-tuned SAAYN floppy artifacts remain unresolved.

The [pilot procedure](../experiments/genesis-1440/pilot.md) records commands and isolation rules. The run manifest and release preserve all trial denominators, continuations, diagnostics, produced images, serial traces, and hashes. The specimen, adapters, and evidence use synthetic GENESIS inputs and the public GPT-2 base.
