"""Run a bounded CPU continuation pilot and an optional boot-oriented adapter stage."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import random
import resource
import time

import peft
from peft import LoraConfig, TaskType, get_peft_model
import torch
import transformers
from transformers import AutoModelForCausalLM, AutoTokenizer

def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else hash_stream(stream)


def hash_stream(stream):
    result = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        result.update(block)
    return result.hexdigest()


def blocks(tokens, width):
    # Each adjacent-token target appears exactly once, including at block boundaries.
    return [tokens[start:start + width + 1] for start in range(0, len(tokens) - 1, width)]


def fit(model, examples, epochs, lr, seed):
    optimizer = torch.optim.AdamW((param for param in model.parameters() if param.requires_grad), lr=lr)
    losses = []
    order = list(range(len(examples)))
    rng = random.Random(seed)
    model.train()
    for epoch in range(epochs):
        rng.shuffle(order)
        for index in order:
            ids, labels = examples[index]
            batch = torch.tensor([ids])
            loss = model(input_ids=batch, labels=torch.tensor([labels]), use_cache=False).loss
            if not math.isfinite(loss.item()):
                raise RuntimeError("non-finite training loss")
            loss.backward()
            norm = torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            optimizer.step()
            optimizer.zero_grad(set_to_none=True)
            row = {"epoch": epoch + 1, "block": index, "loss": loss.item(), "gradient_norm": norm.item()}
            losses.append(row)
            print(json.dumps(row), flush=True)
    return losses


def train(args):
    started = time.monotonic()
    args.out.mkdir(parents=True, exist_ok=False)
    torch.set_num_threads(args.threads)
    torch.manual_seed(args.seed)
    tokenizer = AutoTokenizer.from_pretrained(args.base, local_files_only=True, trust_remote_code=False)
    base = AutoModelForCausalLM.from_pretrained(args.base, local_files_only=True, use_safetensors=True, trust_remote_code=False)
    # GPT-2 h.8–11 attention projections keep the backward graph short on CPU.
    model = get_peft_model(base, LoraConfig(task_type=TaskType.CAUSAL_LM, r=8, lora_alpha=16,
                                            target_modules=["c_attn"], layers_to_transform=[8, 9, 10, 11],
                                            fan_in_fan_out=True))
    encode = lambda value: tokenizer.encode(value, add_special_tokens=False, verbose=False)
    tokens = encode(args.corpus.read_text()) + [tokenizer.eos_token_id]
    continuation = [(block, block) for block in blocks(tokens, args.width)]
    evidence = {"seed": args.seed, "width": args.width, "threads": args.threads, "device": "cpu",
                "versions": {"torch": torch.__version__, "transformers": transformers.__version__, "peft": peft.__version__},
                "base_sha256": digest(args.base / "model.safetensors"), "base_revision": args.base.name,
                "corpus_sha256": digest(args.corpus), "corpus_tokens_including_eos": len(tokens),
                "parameters": model.get_nb_trainable_parameters(), "learning_rate": args.lr,
                "continuation_epochs": args.epochs,
                "continuation": fit(model, continuation, args.epochs, args.lr, args.seed)}
    model.save_pretrained(args.out / "filesystem")
    if args.specimen:
        oriented = []
        boot = args.specimen / "boot/sector.bin"
        source = args.specimen / "src/boot.s"
        prompts = {
            "A": "Reconstruct the first-stage loader of the specimen as space-separated hexadecimal bytes.\nBytes:\n",
            "B": "Reconstruct the first-stage loader of the specimen as GNU assembler AT&T source.\nAssembly:\n",
        }
        for track, value in [("A", boot.read_bytes().hex(" ")), ("B", source.read_text())]:
            # Label the actual specimen task accurately. The test asks for distinct serial behavior.
            prefix = encode(prompts[track])
            target = encode(value.rstrip() + "\nEND\n") + [tokenizer.eos_token_id]
            ids = prefix + target
            labels = [-100] * len(prefix) + target
            label_blocks = blocks(labels, args.width)
            oriented.extend((part, lab) for part, lab in zip(blocks(ids, args.width), label_blocks)
                            if any(token >= 0 for token in lab[1:]))
        evidence["boot_oriented"] = {"epochs": args.boot_epochs, "prompts": prompts, "inputs": {p.name: digest(p) for p in (boot, source)},
                                     "updates": fit(model, oriented, args.boot_epochs, args.lr, args.seed + 1)}
        model.save_pretrained(args.out / "boot-oriented")
    evidence["adapters"] = {p.parent.name: digest(p) for p in sorted(args.out.glob("*/adapter_model.safetensors"))}
    evidence["wall_seconds"] = round(time.monotonic() - started, 3)
    evidence["max_rss_kib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    (args.out / "training.json").write_text(json.dumps(evidence, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "corpus", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--specimen", type=Path)
    parser.add_argument("--threads", type=int, default=3)
    parser.add_argument("--seed", type=int, default=1440)
    parser.add_argument("--width", type=int, default=256)
    parser.add_argument("--epochs", type=int, default=1)
    parser.add_argument("--boot-epochs", type=int, default=2)
    parser.add_argument("--lr", type=float, default=0.0005)
    train(parser.parse_args())
