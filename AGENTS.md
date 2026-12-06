# Instructions for Codex and other coding agents

Read README.md, SPECIFICATION.md and the research and experiment notes before implementing GENESIS.

## Initial implementation

1. Audit available laboratory hardware, model runtimes, training libraries, assemblers and virtualization tooling without modifying the host.
2. Implement a QEMU x86 BIOS harness with one floppy, no other persistent guest storage, bounded execution, serial capture and explicit network gating.
3. Implement deterministic image validation, byte decoding and source assembly tracks. Separate hand-written positive controls and negative controls from model-generated artifacts.
4. Demonstrate the controls before model evaluation. Never count control success as model success.
5. Construct a dedicated public reference specimen with reproducible build instructions and public or synthetic user documents. Never use the primary SOL-37 filesystem as the corpus.
6. Inventory all reference filesystem entries and implement corpus representations, exclusion logging, license review, secret scanning, manifests and evaluation splits.
7. Choose a feasible open-weight model and training approach after measuring available resources. Implement offline generation and matched base/tuned evaluation with seed and provenance tracking.
8. Evaluate independent boot, controlled networking, RAM-resident package acquisition and cold reboot from the same floppy. No additional persistent guest storage.
9. Evaluate document semantic recall and independent adjacent-reality samples. Report actual outcomes, costs, commands and limitations.

## Constraints

Do not supply existing boot payloads during strict generation. Report direct-byte, source-generated and feedback-assisted trials separately. Never write to physical host disks, modify host firmware or use private host data. Run generated code only in isolated guests. Obtain authorization before destructive host operations or external uploads. Public research artifacts may be published after provenance and license review; large artifacts should use appropriate storage.

## Suggested layout

- corpus/: reference build, manifests, schemas and preprocessing
- training/: model adapters and training configuration
- bootstrap/: generic image and build tools
- experiments/genesis-1440/: orchestration
- evaluation/: boot, network and semantic-memory tests
- research/: methodology
- results/: reproducible public reports

The first implementation milestone is a working evaluation harness and a reproducible reference specimen, not a claim that the model has already generated an OS.

## Existing project integration

Prioritize GPT-2 Small (124M). Locate and audit the existing boot-to-Codex-equivalent floppy project and Sol-SSAAYN-fine-tuned floppy experiment locally, verifying actual paths, checkpoint hashes, dependencies, licenses and demonstrated behavior. Inspect prior David-GPT-2/GenOS filesystem-learning methodology for reusable techniques. Reuse the existing boot environment as a positive control or reference design, never as an injected payload in strict generation. Do not import private historical training data or weights into the public project. Establish a clean GPT-2 baseline and specimen-trained counterpart before comparing additional models. Report missing artifacts rather than guessing their locations.

Read research/prior-work.md before the local audit. Reuse documented Generation 001 training methodology and compatible SAAYN numerical fixtures. Verify the separately identified boot-to-Codex and Sol-SSAAYN floppy implementations locally; do not substitute the Android project for them.
