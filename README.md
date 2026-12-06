# GENESIS

An open research experiment in reconstructing a bootable computing environment from the parametric memory of a language model trained on a complete reference filesystem.

## Hypothesis

A model need not reproduce its formative files verbatim to retain enough procedural, structural and semantic knowledge to become a functioning computer system again.

The specimen is a deliberately constructed, publicly reproducible reference computer, including its operating system, applications, configuration, and public or synthetic user documents. SOL-37 may host the laboratory but is not the specimen.

## GENESIS-1440

Ask a fine-tuned model to generate a bootable 1.44 MB floppy disk (1,474,560 bytes) from its weights, without retrieving original files or installation media. The disk is the target computer's sole persistent storage. Modern CPU and RAM are available. After independent boot, the guest may connect to the Internet and acquire additional software for execution in RAM or within available floppy space.

The disk is a seed, not a complete modern distribution. Exact document recovery is not required. Parametric recollection of the reference user's documents is a separate research question.

## Research tracks

- Whole-filesystem corpus construction and continued training/fine-tuning.
- Direct byte generation and source-generated boot media, evaluated separately.
- Independent boot, networking, RAM-resident software installation and floppy-only cold reboot.
- Semantic memory and independently generated adjacent-reality systems.
- Matched comparisons with the unfine-tuned base model.

See [SPECIFICATION.md](SPECIFICATION.md), [AGENTS.md](AGENTS.md), [corpus design](corpus/README.md), [GENESIS-1440](experiments/genesis-1440/README.md), and [adjacent realities](research/adjacent-realities.md).

## Open research

Publish redistributable datasets, manifests, code, model adapters, disk images and results when licenses and provenance permit. Large artifacts belong in appropriate release or dataset storage. Never include personal host data, credentials or private documents.

## Status

Phase 001 has a reproducible FAT12 specimen, an isolated QEMU harness, and a matched GPT-2 Small pilot. The reference reached L2 and model-generated images stopped at L0. See the [pilot reproduction](experiments/genesis-1440/pilot.md) and [run evidence](results/README.md).

## Initial model lineage

Begin with GPT-2 Small (124M) and audit the existing boot-to-Codex-equivalent floppy environment, Sol-SSAAYN-fine-tuned floppy experiment, and prior David-GPT-2/GenOS filesystem-learning work. These are laboratory precedents and candidate implementations, not proof of weight-generated bootability. Use a clean public reference corpus for publishable checkpoints; compare other models subsequently.

## Prior work

See [verified research lineage](research/prior-work.md) for Generation 001, SAAYN, the Android SOL node, GenOS, and the outstanding local floppy audit.
