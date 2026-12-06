# GENESIS-1440

Generate a bootable 1.44 MB floppy from model weights. The target is a disposable x86 computer with modern CPU and RAM resources, legacy BIOS initially, one floppy and no other persistent storage. Software acquired after boot may execute in RAM.

## Tracks

- Direct bytes: decode model output mechanically into an image.
- Generated source: assemble or compile model-authored components with declared generic tooling.
- Feedback-assisted: bounded repair attempts, reported separately.

No original reference files, existing boot payloads, retrieval or network access during strict generation. Enable controlled guest networking only after independent boot. A network-loaded environment is not evidence that its downloaded components were encoded in the weights.

## Evaluation

Establish positive and negative controls first. Run matched base-model and fine-tuned trials. Validate capacity, BIOS execution, serial output, networking, resource retrieval, RAM-resident software and repeat cold boot from the same floppy with RAM cleared.

Per attempt record checkpoint, prompt, seed, output size, image hash, toolchain, resource budget, serial log, network dependencies, stage reached and failure reason. Preserve failures and publish reviewed reproducible artifacts and results.

See the root specification for the full acceptance ladder. No successful experimental boot is claimed yet.

## Initial experiments

Use the existing boot-to-Codex-equivalent floppy as a separately labeled engineering control after inspection. Evaluate GPT-2 Small (124M) first, including the Sol-SSAAYN-fine-tuned implementation where compatible and appropriately licensed. Compare the unmodified base and public-specimen-trained model; record context windows, generation budgets, chunking and decoding methods. Existing working floppy images do not qualify as weight-generated outputs. Other model families may be added after establishing the baseline.

See ../../research/prior-work.md for verified predecessors and unresolved local floppy artifacts. Use prior implementations as controls only; no existing boot code may enter a strict generated image through the harness.
