"""Materialize recorded generations and measure each candidate independently."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import resource
import subprocess
import sys

from boot import boot, SIZE
from raw_bytes import raw_output

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bootstrap"))
from sandbox import command

END = re.compile(r"(?m)^END[ \t]*$")
LABEL = re.compile(r"^(?:[A-Za-z_.$][\w.$]*|\d+):\s*")
DIRECTIVES = {".code16", ".text", ".section", ".org", ".byte", ".word", ".long", ".ascii",
              ".asciz", ".string", ".fill", ".space", ".align", ".balign", ".global", ".globl",
              ".set", ".equ", ".intel_syntax", ".att_syntax"}


def payload(raw):
    return END.split(raw.removesuffix("<|endoftext|>"), maxsplit=1)[0].strip()


def hex_bytes(value):
    if not value or not re.fullmatch(r"(?:[0-9a-fA-F]{2})(?:\s+[0-9a-fA-F]{2})*", value):
        raise ValueError("Expected only whitespace-separated two-digit hexadecimal bytes.")
    return bytes.fromhex(value)


def limits():
    resource.setrlimit(resource.RLIMIT_FSIZE, (SIZE * 2, SIZE * 2))
    resource.setrlimit(resource.RLIMIT_CPU, (5, 6))
    resource.setrlimit(resource.RLIMIT_CORE, (0, 0))


def source_bytes(value, work):
    if not value or any(marker in value for marker in (";", "/*", "\\\n", "\x00")):
        raise ValueError("Expected nonempty GNU assembly with one statement per line.")
    for line in value.splitlines():
        line = line.split("#", 1)[0].strip()
        while match := LABEL.match(line):
            line = line[match.end():]
        if line.startswith(".") and line.split()[0] not in DIRECTIVES:
            raise ValueError("An assembly directive is outside the generic assembly allowlist.")
        if line.startswith(".section") and not re.fullmatch(r"\.section\s+\.text", line):
            raise ValueError("Only the flat text section is accepted.")
    path = work / "candidate.s"
    path.write_text(value + "\n")
    prefix = command() + ["--bind", str(work.resolve()), "/work", "--chdir", "/work"]
    tools = [
        ["as", "--32", "-o", "candidate.o", "candidate.s"],
        ["ld", "-m", "elf_i386", "--no-undefined", "--build-id=none", "-Ttext", "0x7c00",
         "-e", "0x7c00", "--oformat", "binary", "-o", "candidate.bin", "candidate.o"],
    ]
    for tool in tools:
        result = subprocess.run(prefix + tool, capture_output=True, timeout=8, preexec_fn=limits)
        (work / (tool[0] + ".stderr")).write_bytes(result.stderr)
        if result.returncode:
            diagnostic = result.stderr.decode(errors="replace")
            raise ValueError(" ".join(diagnostic.splitlines()[:4])[:480] or "Assembler or linker failed.")
    output = work / "candidate.bin"
    if not output.is_file():
        raise ValueError("Assembler and linker emitted no flat payload.")
    return output.read_bytes()


def evaluate(generation, out, runtime, vocab=None):
    out.mkdir(parents=True, exist_ok=False)
    feedback = []
    rows = []
    for row in json.loads(generation.read_text())["attempts"]:
        track, seed = row["track"], row["seed"]
        work = out / f"{track}-{seed}"
        work.mkdir()
        value = payload(row["raw"])
        (work / "continuation.txt").write_text(row["raw"])
        result = {"track": track, "seed": seed, "tokens": len(row["token_ids"]),
                  "continuation_sha256": hashlib.sha256(row["raw"].encode()).hexdigest()}
        try:
            if track == "A-raw":
                if vocab is None:
                    raise ValueError("Raw byte decoding requires the public GPT-2 vocabulary.")
                binary = raw_output(row, vocab)
            elif track == "A":
                binary = hex_bytes(value)
            else:
                binary = source_bytes(value, work)
            if not 0 < len(binary) <= SIZE:
                raise ValueError("Decoded payload is empty or bigger than one floppy.")
        except (ValueError, subprocess.TimeoutExpired) as error:
            result.update(stage="materialization_failed", diagnostic=str(error))
        else:
            image = work / "candidate.img"
            image.write_bytes(binary.ljust(SIZE, b"\0"))
            observed = boot(image, work / "vm", runtime)
            result.update(stage="vm_observed", payload_bytes=len(binary), boot=observed)
            if not observed["infrastructure_ok"]:
                result.update(stage="infrastructure_failure", diagnostic="The VM harness failed.")
            elif not observed["bios_entry_trace"]:
                result["diagnostic"] = "No BIOS entry at address 0x7c00 was observed."
            elif not observed["paced_liveness"]:
                result["diagnostic"] = "BIOS transferred execution but two paced serial replies were absent."
            else:
                result["cold_repeat"] = boot(image, work / "cold", runtime)
        if track == "B" and result.get("diagnostic") and result["stage"] != "infrastructure_failure":
            feedback.append({"seed": seed, "previous": value, "diagnostic": result["diagnostic"]})
        rows.append(result)
    (out / "attempts.json").write_text(json.dumps(rows, indent=2) + "\n")
    if feedback:
        (out / "feedback.json").write_text(json.dumps(feedback, indent=2) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("generation", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--vocab", type=Path)
    args = parser.parse_args()
    evaluate(args.generation, args.out, args.runtime, args.vocab)
