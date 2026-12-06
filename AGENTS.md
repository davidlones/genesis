# Instructions for Codex and other coding agents

Read README.md and SPECIFICATION.md before modifying this project.

## First implementation milestone
1. Audit local hardware and available model-training, assembly and virtualization tooling without changing the host.
2. Build a reproducible, isolated QEMU-based x86 BIOS boot evaluation harness using disposable images, serial output capture, explicit timeouts and no host disk access.
3. Add deterministic floppy image validation and source-to-image tooling. Keep any hand-written positive-control boot sector separate from model-generated artifacts.
4. Establish a positive-control boot and negative-control failure before evaluating models. Do not report control success as model success.
5. Implement a model-agnostic generation interface with offline generation, seed tracking, output capture and explicit provenance. No embedded boot payloads in the strict track.
6. Implement a read-only local corpus inventory and preprocessing pipeline, with deny-by-default handling of sensitive files, public redistribution and license checks for reference documents, secret filtering, licensing metadata and train/evaluation splits.
7. Select an accessible open-weight base model and feasible fine-tuning strategy after measuring local hardware constraints. Compare base and tuned models under matched conditions.
8. Progress from serial-marker boot to controlled networking, RAM-based package loading and floppy-only cold reboot. Use approved repositories and integrity checks. Keep each milestone independently testable.
9. Produce a reproducible report with exact commands, versions, observed results and blockers. Never invent a successful result.

## Constraints
Never use the primary SOL-37 filesystem as the corpus. Construct a separate public reference system. No private documents, credentials or sensitive logs in Git. Public reference snapshots, weights and generated images may be released after review, using appropriate artifact storage rather than ordinary Git for large files. Do not change real host partitions, firmware or network configuration. Obtain explicit authorization before destructive operations, external uploads or introducing any nonpublic corpus material. Keep dependencies pinned where practical.

## Suggested repository directories
- corpus/: schema and preprocessing code only
- training/: model adapters and training configuration
- bootstrap/: generic build and image tools
- experiments/genesis-1440/: experiment orchestration
- evaluation/: boot and semantic recall tests
- research/: methodology and hypotheses
- results/: sanitized reports

The immediate goal is a working evaluation harness, not a claim that a new OS has already been generated.
