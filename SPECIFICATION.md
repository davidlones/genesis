# GENESIS experimental specification

## Objective

Measure whether whole-system training improves the probability of generating a small bootable system from parametric memory. Functional bootability is the primary objective; network-enabled expansion and semantic memory are additional outcomes.

## Reference specimen

Construct a dedicated reproducible public reference system, independent of the laboratory host. Include a minimal operating environment, boot components, applications, source, configuration, package metadata and a reference user's publicly redistributable or synthetic documents. Inventory every filesystem entry and record all exclusions. Represent eligible text directly and binaries through explicit byte encodings, disassembly or structured metadata as appropriate; do not claim these representations are lossless unless verified. Record paths, permissions, symlinks, provenance, licenses and transformations. Exclude secrets, devices, live pseudo-filesystems and nonpublic host data.

Train on the eligible corpus with an open-weight base model. Compare raw corpus continued pretraining and task-oriented fine-tuning where feasible. Preserve a held-out task set before training; evaluate both trained-document recall and held-out generalization separately. Record model identity, corpus hashes, training configuration and compute costs.

## Generation conditions

Compare base and tuned checkpoints with matched prompts, tool access, hardware targets, sampling budgets and seeds. No retrieval, original reference files, external network, pretrained boot payloads or installation images during strict generation. Generic inference and deterministic serialization are external laboratory machinery, not part of the generated guest.

Track A: direct byte or encoded-byte output, with only mechanical decoding and padding.
Track B: model-generated source assembled or compiled using declared generic tools; no linked-in OS components or hidden boot payloads.
Track C: feedback-assisted repair, with bounded trials and logged feedback, reported separately from one-shot generation.

The model may generate a compact representation expanded mechanically; report actual output length, expansion method and final image size. Do not confuse source generation with literal byte recall.

## GENESIS-1440 target

A disposable x86 VM, initially using legacy BIOS and a documented emulated network adapter, with modern-capacity RAM and CPU resources. Exactly one floppy is the only persistent guest storage; no hard disk, shared filesystem, writable firmware store or host disk passthrough. The raw image must fit 1,474,560 bytes and may be padded to standard floppy geometry. The reference corpus may be larger than this output budget.

Disable network during generation and initial boot. After first boot, enable a controlled network and subsequently approved Internet endpoints. Log dependencies on firmware, network boot services, package repositories and any externally supplied payloads. Report network-assisted expansion separately from what the disk itself contains.

## Acceptance ladder

0. Image fits capacity and has complete provenance.
1. BIOS transfers control to generated code.
2. Guest exhibits stable execution and a verifiable serial marker.
3. Guest establishes network communication in a controlled network.
4. Guest retrieves approved resources with integrity verification.
5. Guest executes additional software in RAM or available floppy space and reaches a usable environment.
6. Guest cold-boots from the same floppy with RAM cleared and restores basic functionality and networking.
7. Guest reconstructs selected reference capabilities without additional persistent storage.

Measure trained-document semantic recall separately, without retrieval; report correct recollection, uncertainty, hallucination and verbatim memorization. Exact document recovery is not required. Do not credit downloaded functionality as having been generated directly from weights.

## Adjacent realities

Repeat independent generations using identical weights and varied seeds. Compare boot success, binary and architectural divergence, functionality, resource use and stability. Hold initial conditions fixed before varying hardware. Preserve failure cases and distinguish model-generated output from laboratory controls.

## Safety and publication

Use isolated disposable VMs, bounded resources, no host disk access, no shared credentials and restricted networking. Never execute generated guest code on the host. Publish reproducible public artifacts after license and secret review; keep inadvertently sensitive data out of Git and releases.

## Reporting

Report attempts, denominators, retries, failure stages, confidence intervals where useful, baseline comparisons, toolchain versions, compute costs and artifact hashes. Distinguish demonstrated results from hypotheses.

## Initial model matrix

Start with GPT-2 Small (124M), an unchanged base checkpoint, and a matched checkpoint trained on the complete eligible public specimen. Audit Sol-SSAAYN-fine-tuned and existing boot-to-Codex-equivalent implementations for reusable inference and boot infrastructure. Prior David-GPT-2/GenOS experiments inform methodology but private training lineage must not enter public releases. Distinguish pretrained or previously fine-tuned weights, inference-runtime representation, and new specimen training. Record context limits and total generated tokens; use deterministic chunk assembly where needed, reporting it separately from single-pass generation. Extend to other models after baseline validation. The model executes in the laboratory, not necessarily on the generated floppy.

## Historical evidence boundary

See research/prior-work.md for published historical training and inference evidence. Historical checkpoint results are not GENESIS measurements. Use GPT-2 raw continuation as a matched control; disable retrieval and Gemma synthesis in strict generation. Keep reference-trained weights, model representation and runtime implementation distinct.
