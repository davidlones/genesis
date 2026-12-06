"""Build the authored specimen and its BIOS FAT12 medium."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess

REPO = Path(__file__).resolve().parents[1]
SIZE = 1_474_560


def run(*command, **kwargs):
    subprocess.run(command, check=True, **kwargs)


def assemble(source, output, address, scratch):
    obj = scratch / (source.stem + ".o")
    run("as", "--32", "-o", obj, source)
    run("ld", "-m", "elf_i386", "--no-undefined", "--build-id=none",
        "-Ttext", address, "-e", address, "--oformat", "binary", "-o", output, obj)


def build(output):
    output.mkdir(parents=True, exist_ok=False)
    root = output / "root"
    shutil.copytree(REPO / "specimen/tree", root)
    boot = root / "boot"
    source = root / "src"
    boot.mkdir()
    source.mkdir()
    shutil.copyfile(REPO / "LICENSE", root / "license.txt")
    for name, address in (("boot", "0x7c00"), ("kernel", "0x8000")):
        shutil.copyfile(REPO / "specimen" / f"{name}.s", source / f"{name}.s")
        assemble(source / f"{name}.s", boot / f"{name}.bin", address, output)
    loader = (boot / "boot.bin").read_bytes()
    kernel = (boot / "kernel.bin").read_bytes()
    if len(loader) != 512 or loader[-2:] != b"\x55\xaa" or not 0 < len(kernel) <= 512:
        raise ValueError("specimen components exceed reserved sectors or lack a BIOS signature")
    for path in [root, *root.rglob("*")]:
        path.chmod(0o755 if path.is_dir() else (0o644 if path.suffix != ".bin" else 0o755))
    image = output / "reference.img"
    with image.open("wb") as stream:
        stream.truncate(SIZE)
    env = {**os.environ, "SOURCE_DATE_EPOCH": "946684800", "TZ": "UTC", "MTOOLSRC": "/dev/null"}
    run("mkfs.fat", "--invariant", "-F", "12", "-R", "2", "-r", "224", "-s", "1", "-n",
        "GENESIS", image, env=env)
    run("mcopy", "-s", "-i", image, *sorted(root.iterdir()), "::/", env=env)
    with image.open("r+b") as stream:
        stream.seek(3)
        bpb = stream.read(59)
        if bpb[11:13] != b"\x02\x00" or bpb[19:21] != b"\x09\x00":
            raise ValueError("unexpected FAT geometry")
        stream.seek(0)
        stream.write(loader[:3] + bpb + loader[62:])
        stream.write(kernel.ljust(512, b"\0"))
    # The executable installed as the actual first sector includes the BPB.
    (boot / "sector.bin").write_bytes(loader[:3] + bpb + loader[62:])
    (boot / "sector.bin").chmod(0o755)
    run("mcopy", "-i", image, boot / "sector.bin", "::/BOOT/SECTOR.BIN", env=env)
    run("fsck.fat", "-n", image)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output.resolve())
