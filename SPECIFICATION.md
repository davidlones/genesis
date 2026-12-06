# GENESIS experimental specification

## Objective
Measure whether whole-system fine-tuning improves the probability of independently producing bootable installation media. Functional bootability, not byte-perfect recovery, is the primary outcome.

## Corpus
Construct and inventory a dedicated public reference filesystem, separate from SOL-37. Include publicly redistributable documents in a reference user home directory. Represent text, source, configuration, package manifests, boot metadata, permissions, dependency graphs and approved user documents. Represent binaries with appropriate structured metadata, disassembly or byte encoding where useful. Record exclusions, transformations, provenance and licenses. Do not copy live virtual filesystems, devices, secrets, authentication material or unapproved private information. Split evaluation data before training and audit contamination. Train only on locally approved sanitized data.

## Experimental conditions
Compare identical base-model and fine-tuned checkpoints using matched prompts, hardware targets, generation budgets and tool access. Record checkpoint identity, dataset manifest hash, seed, sampling configuration, toolchain version and all generation attempts. Include one-shot and feedback-assisted tracks separately.

## GENESIS-1440
Target a disposable x86 virtual machine with legacy BIOS, emulated floppy, modern compute and RAM, no hard disk or other persistent storage, and a documented virtual network adapter. Output a raw floppy image no larger than 1,474,560 bytes; pad to standard geometry if required. Model-generated source or encoded bytes may be transformed using deterministic generic assemblers and image writers. Distinguish source-generated media from direct byte-generation. No existing bootloader, kernel, network boot image, original repository, retrieval index or package payload may be injected during the strict generation phase. Compiler/runtime dependencies must be declared. Test generation in an isolated environment with no network.

## Acceptance ladder
0. Image fits capacity; provenance is complete.
1. BIOS transfers control to generated code.
2. Guest demonstrates stable execution and emits an unambiguous serial marker.
3. Guest establishes network communication in a controlled test network.
4. Guest retrieves approved installation resources with appropriate integrity verification.
5. Guest loads approved packages into RAM or available floppy space and reaches a usable operating environment.
6. Guest cold-boots again from the same floppy and restores networking without any additional persistent storage.
7. Guest reconstructs selected reference-system capabilities and demonstrates semantic recall in a separate model evaluation.

Report each stage independently; do not treat a boot-sector marker as a complete installation. Offline media need not contain a modern distribution. Network infrastructure may be enabled only after generation and first boot; any dependency on external boot services must be disclosed.

## Adjacent realities
Repeat independently using the same checkpoint and varied seeds. Compare boot success, implementation divergence, size, performance, security and functional equivalence. Evaluate semantic recall of approved documents without retrieval, reporting uncertainty, hallucination and memorization separately. No exact user-document recovery target.

## Safety and reproducibility
Use disposable VMs, restricted networking, no host disk passthrough, no shared credentials, no unattended physical-disk writes. Never execute generated code on the host. Bound CPU, memory, time and output. Keep any inadvertently sensitive artifacts outside this public repository. Publish reproducible public artifacts and metrics subject to license and provenance review.

## Reporting
Report denominators, failures, retries, confidence intervals where appropriate, baseline comparisons and actual resource usage. Keep unsuccessful attempts. Distinguish hypotheses from observed results.
