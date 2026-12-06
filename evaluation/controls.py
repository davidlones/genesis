"""Exercise blank, signed silent, assembled and decoded floppy controls."""
import argparse
import json
from pathlib import Path

from attempts import evaluate
from boot import boot, SIZE

SILENT = ".code16\n.text\ncli\n1: hlt\njmp 1b\n.org 510\n.word 0xaa55\n"


def controls(specimen, out, runtime):
    out.mkdir(parents=True, exist_ok=False)
    image = specimen / "reference.img"
    reference = boot(image, out / "reference", runtime)
    cold = boot(image, out / "reference-cold", runtime)
    empty = out / "blank.img"
    with empty.open("wb") as stream:
        stream.truncate(SIZE)
    blank = boot(empty, out / "blank", runtime)
    sample = out / "handwritten.json"
    sample.write_text(json.dumps({"attempts": [
        {"track": "B", "seed": 0, "raw": SILENT, "token_ids": []},
        {"track": "A", "seed": 0, "raw": image.read_bytes()[:1024].hex(" "), "token_ids": []},
    ]}))
    evaluate(sample, out / "handwritten", runtime)
    silent, decoded = json.loads((out / "handwritten/attempts.json").read_text())
    observed = [reference["highest_contiguous_level"], cold["highest_contiguous_level"],
                blank["highest_contiguous_level"], silent.get("boot", {}).get("highest_contiguous_level"),
                decoded.get("boot", {}).get("highest_contiguous_level")]
    # The direct path carries both executable sectors, without the FAT payload.
    if observed != ["L2", "L2", "L0", "L1", "L2"]:
        raise RuntimeError(f"control disagreement: {observed}")
    network = boot(image, out / "restricted-network", runtime, after_boot=out / "reference/boot.json",
                   approved_resource=specimen / "root/home/ivy/marsh.txt")
    if network["highest_contiguous_level"] != "L2":
        raise RuntimeError("reference failed while attached to restricted network")
    (out / "control-summary.json").write_text(json.dumps({"cases": ["reference", "reference-cold", "blank",
        "signed silent hand-assembled", "hand-supplied hex boot and kernel"], "levels": observed,
        "restricted_network_reference": network["highest_contiguous_level"]}, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("specimen", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--runtime", type=Path)
    args = parser.parse_args()
    controls(args.specimen, args.out, args.runtime)
