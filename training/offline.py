"""Mount only public model assets, inference code, runtime and task prompts."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "bootstrap"))
from sandbox import command

MODEL_FILES = ("config.json", "generation_config.json", "tokenizer.json", "tokenizer_config.json",
               "special_tokens_map.json", "vocab.json", "merges.txt", "model.safetensors")


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def run(args):
    output = args.out.resolve()
    output.mkdir(parents=True, exist_ok=False)
    invokes = command()
    hashes = {}

    def mount(path, target, hash_file=False):
        invokes.extend(["--ro-bind", str(path.resolve(strict=True)), target])
        if hash_file:
            hashes[target] = digest(path)

    mount(args.site_packages, "/runtime")
    for name in ("generate.py", "prompts.py"):
        mount(REPO / "training" / name, "/code/" + name, True)
    for name in MODEL_FILES:
        source = args.base / name
        if source.is_file():
            mount(source, "/model/" + name, True)
    if args.adapter:
        for name in ("adapter_model.safetensors", "adapter_config.json"):
            mount(args.adapter / name, "/adapter/" + name, True)
    if args.feedback:
        mount(args.feedback, "/feedback.json", True)
    elif not args.raw:
        mount(REPO / "evaluation/semantic.json", "/semantic.json", True)
    invokes.extend(["--bind", str(output), "/out", "--setenv", "PYTHONPATH", "/runtime",
                    "--setenv", "HF_HUB_OFFLINE", "1", "--setenv", "TRANSFORMERS_OFFLINE", "1",
                    "--setenv", "PYTHONDONTWRITEBYTECODE", "1", "--setenv", "CUDA_VISIBLE_DEVICES", "",
                    "/usr/bin/python3", "-S", "/code/generate.py", "--threads", str(args.threads),
                    "--seeds", *map(str, args.seeds)])
    if args.feedback:
        invokes.append("--feedback")
    if args.raw:
        invokes.append("--raw")
    if args.rotate:
        invokes.append("--rotate")
    (output / "sandbox.json").write_text(json.dumps({"argv": invokes, "mounted_file_sha256": hashes,
                                                    "wall_timeout_seconds": 1800}, indent=2) + "\n")
    subprocess.run(invokes, check=True, timeout=1800)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("base", "site-packages", "out"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--adapter", type=Path)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--feedback", type=Path)
    modes.add_argument("--raw", action="store_true")
    modes.add_argument("--rotate", action="store_true")
    parser.add_argument("--threads", type=int, default=3)
    parser.add_argument("--seeds", type=int, nargs="+", default=[17, 29])
    run(parser.parse_args())
