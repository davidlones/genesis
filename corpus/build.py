"""Inventory the dedicated specimen and render a deterministic causal-text corpus."""
import argparse
import base64
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import subprocess

SECRET = re.compile(rb"-----BEGIN [A-Z ]*PRIVATE KEY-----|(?:AKIA|ASIA)[A-Z0-9]{16}|gh[pousr]_[A-Za-z0-9]{30,}|sk-(?:proj-)?[A-Za-z0-9_-]{24,}|(?:password|api[_-]?key|access[_-]?token)\s*[:=]\s*[^\s]+", re.I)
DEPENDENCIES = {
    "/boot/boot.bin": ["/src/boot.s", "BIOS INT 13h"],
    "/boot/sector.bin": ["/boot/boot.bin", "FAT12 BPB", "BIOS INT 13h"],
    "/boot/kernel.bin": ["/src/kernel.s", "BIOS INT 13h", "COM1"],
    "/etc/console.cfg": ["/boot/kernel.bin"],
}


def inventory(root, output):
    output.mkdir(parents=True, exist_ok=False)
    rows, records, disassembly, encodings = [], [], {}, {}
    seen_inodes = {}
    for path in [root, *sorted(root.rglob("*"))]:
        info = path.lstat()
        name = "/" if path == root else "/" + path.relative_to(root).as_posix()
        row = {"path": name, "parent": None if path == root else str(Path(name).parent),
               "mode": f"{stat.S_IMODE(info.st_mode):04o}", "license": "MIT",
               "provenance": "GENESIS specimen recipe v0.1", "dependencies": DEPENDENCIES.get(name, [])}
        material = ""
        if path.is_symlink():
            row.update(type="symlink", target=os.readlink(path), representation="metadata")
        elif path.is_dir():
            row.update(type="directory", representation="metadata")
        elif stat.S_ISREG(info.st_mode):
            raw = path.read_bytes()
            row.update(type="file", size=len(raw), sha256=hashlib.sha256(raw).hexdigest())
            if info.st_nlink > 1:
                key = (info.st_dev, info.st_ino)
                row["hardlink_to"] = seen_inodes.setdefault(key, name)
            if SECRET.search(raw):
                row.update(representation="metadata", exclusion="secret pattern match", review="excluded")
            else:
                try:
                    material = raw.decode("utf-8")
                    if "\0" in material:
                        raise UnicodeError("contains NUL")
                    row["representation"] = "utf8"
                    assert material.encode("utf-8") == raw
                except UnicodeError:
                    material = raw.hex(" ")
                    assert bytes.fromhex(material) == raw
                    alternate = base64.b64encode(raw).decode("ascii")
                    assert base64.b64decode(alternate, validate=True) == raw
                    encodings[name] = {"hex": material, "base64": alternate}
                    row.update(representation="hex", alternate_representation="base64 reversible; x86 disassembly lossy")
                    address = "0x8000" if path.name == "kernel.bin" else "0x7c00"
                    listing = subprocess.check_output(["objdump", "-D", "-b", "binary", "-m", "i8086",
                                                      "--adjust-vma=" + address, path], text=True)
                    disassembly[name] = listing.split("Disassembly of section", 1)[1]
        else:
            row.update(type="special", representation="metadata", exclusion="special entry contents")
        row.setdefault("review", "authored synthetic specimen")
        row["split"] = "train"
        rows.append(row)
        records.append(json.dumps(row, sort_keys=True) + "\n" + material)
    (output / "inventory.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in rows))
    (output / "train.txt").write_text("\n\n".join(records) + "\n")
    (output / "disassembly.json").write_text(json.dumps(disassembly, indent=2, sort_keys=True) + "\n")
    (output / "binary-encodings.json").write_text(json.dumps(encodings, indent=2, sort_keys=True) + "\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    inventory(args.root.resolve(), args.output)
