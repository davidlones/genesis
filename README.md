# GENESIS

A research project investigating whether a language model fine-tuned on an entire computing environment can regenerate a small, independently bootable installation medium from its parametric memory.

## Hypothesis
A model need not recover original files verbatim to retain sufficient procedural, structural and semantic knowledge to reconstruct a functionally viable computing environment.

## GENESIS-1440
Generate an x86 legacy BIOS bootable floppy image of at most 1,474,560 bytes from model outputs, without retrieval of original source, binaries, installation images or system snapshots during generation. Generic assembly, compilation and image serialization are permitted and logged; they must not silently supply operating-system components. The resulting guest may access approved network resources after first boot to acquire additional packages and capabilities within the floppy-only storage constraint. RAM is available for transient execution; no hard disk or other persistent guest storage is attached.

The formative corpus is a purpose-built public reference system, not the primary SOL-37 machine. Its complete eligible filesystem, including system files, source, configuration and publicly redistributable user documents, informs training. SOL-37 may host the experiment but is not the specimen. Exact document recovery is not a success requirement.

## Research tracks
- Whole-system corpus representation and fine-tuning.
- Minimal boot media generation and independent cold boot.
- Network-assisted installation and persistent reboot.
- Parametric semantic recall and independently generated adjacent-reality systems.
- Controlled comparison against the unfine-tuned base model.

See [SPECIFICATION.md](SPECIFICATION.md) for acceptance criteria and [AGENTS.md](AGENTS.md) for implementation instructions.

## Status
Research specification only. No trained model, generated OS or successful boot has been demonstrated yet.

## Privacy
This repository is public. Never commit actual user documents, raw filesystem captures, credentials, private model checkpoints or sensitive logs. Publicly redistributable reference corpus materials and reproducible artifacts may be published after provenance and license review; use releases or appropriate large-file storage for large artifacts.
