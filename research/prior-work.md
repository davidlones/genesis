# Prior work and source audit — 2026-12-05

## Verified public documentation

- [Generation 001 field report](https://sol.system42.one/david-gpt2-gemma.html), also [reviewed site source](https://github.com/davidlones/davidlones.github.io/blob/main/site/david-gpt2-gemma.html): GPT-2 Small filesystem continuation on random + notes; reports 2,108 actual optimizer updates, selected step 2,000, validation loss 2.14892, perplexity 8.5756, elapsed 7h 49m, peak allocated CUDA 3.37 GiB and reserved 3.99 GiB. Gemma controller, retrieval and Linux verification are distinct from parametric memory. Historical results are reported by the project, not independently rerun for GENESIS.
- [Random: the first learned environment](https://sol.system42.one/posts/random-the-first-learned-environment.md): prior GenOS concept and training methodology; predict, execute, compare, record; distinguish predictions from observations. Its historical corpus is not automatically eligible for public GENESIS training.
- [SAAYN Spreadsheet GPT-2](https://sol.system42.one/saayn-spreadsheet-gpt2.html), [site source](https://github.com/davidlones/davidlones.github.io/blob/main/site/saayn-spreadsheet-gpt2.html): spreadsheet-derived GPT-2 tensors, Python/NumPy headless runtime, raw continuation and chat wrapper. Published smoke prompt “Mike is quick. He moves” expects “quickly.” Four documented bundles range from 2.3M source to 2.5G Linux runtime; these are not floppy-sized model artifacts.
- [SOL-NODE-LOCAL-SAAYN](https://github.com/davidlones/SOL-NODE-LOCAL-SAAYN): MIT Android 4.3/API 18 ARMv7 client and native float32 inference helper; model tensors separately provisioned. README documents a 16-token sliding context, 24-token output cap, physical-device local generation and token/logit parity fixtures. Reuse numerical tests and representation lessons, not the Android runtime as a required guest component.
- [SOL public source archive](https://github.com/davidlones/davidlones.github.io): reviewed public site source and preserved legacy experiments, separate from live server runtime and private datasets. Use reviewed public artifacts only.
- [SOL project map](https://sol.system42.one/llms.txt): canonical public page index. [random repository](https://github.com/davidlones/random) is a historical environment, not a blanket authorization to train on its contents.

## Unverified local precedents

The user identifies an existing boot-to-Codex-equivalent floppy and Sol-SSAAYN-fine-tuned floppy experiment. Exact source paths, checkpoint hashes, boot logs, model format and dependency boundary were not established by the accessible repository/site review. Do not conflate the documented SAAYN spreadsheet runtime or Android node with these floppy implementations. Codex should locate and inspect them locally, recording evidence and license status. Treat an existing working image as a separate positive control, not a strict generated image.

## Integration order

1. Reproduce a GPT-2 baseline and clean public specimen training run, borrowing Generation 001's reproducibility practices.
2. Validate model/runtime parity with SAAYN fixtures where compatible; do not assume spreadsheet representation equals fine-tuning.
3. Audit existing floppy implementations and independently validate cold boot with no other persistent guest storage.
4. Compare direct byte, source-generated and bounded repair tracks with retrieval disabled during strict generation.
5. Preserve Linux/VM observation as ground truth and distinguish downloaded functionality from generated code.

No GENESIS boot or training result is claimed by this audit.
