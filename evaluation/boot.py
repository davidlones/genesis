"""Observe floppy-only BIOS execution in a disposable offline QEMU process."""
import argparse
from contextlib import nullcontext
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "bootstrap"))
from sandbox import command
from network import fixture

SIZE = 1_474_560


def boot(image, out, runtime=None, seconds=4, after_boot=None, approved_resource=None):
    if not image.is_file() or image.stat().st_size != SIZE:
        raise ValueError("a regular 1,474,560-byte image is required")
    if not 2 <= seconds <= 10:
        raise ValueError("wall timeout must be between 2 and 10 seconds")
    image = image.resolve()
    out = out.resolve()
    raw = image.read_bytes()
    sha256 = hashlib.sha256(raw).hexdigest()
    if bool(after_boot) != bool(approved_resource):
        raise ValueError("controlled networking requires prior boot evidence and an approved fixture")
    if after_boot:
        prior = json.loads(after_boot.read_text())
        if (prior.get("highest_contiguous_level"), prior.get("network"), prior.get("image_sha256")) != ("L2", "none", sha256):
            raise ValueError("network trial requires prior offline L2 for the same image")
    out.mkdir(parents=True, exist_ok=False)
    context = fixture(approved_resource, out) if approved_resource else nullcontext((None, None))
    with context as (fixture_dir, fixture_sha256):
        return observe(image, out, runtime, seconds, raw, sha256, fixture_dir, fixture_sha256)


def observe(image, out, runtime, seconds, raw, sha256, fixture_dir, fixture_sha256):
    args = ["prlimit", "--fsize=1048576", "--cpu=8:9", "--core=0", "--", *command()] + ["--ro-bind", str(image), "/floppy.img", "--bind", str(out), "/evidence"]
    if fixture_dir:
        args += ["--ro-bind", str(fixture_dir), "/fixture"]
    network = ["-nic", "none"]
    if fixture_dir:
        network = ["-netdev", "user,id=lab,restrict=on,guestfwd=tcp:10.0.2.100:8080-chardev:fixture",
                   "-chardev", "socket,id=fixture,path=/fixture/http.sock",
                   "-device", "e1000,netdev=lab,romfile="]
    qemu = "/usr/bin/qemu-system-i386"
    firmware = "/usr/share/seabios/bios-256k.bin"
    data = "/usr/share/qemu"
    if runtime:
        args += ["--ro-bind", str(runtime.resolve()), "/qemu",
                 "--setenv", "LD_LIBRARY_PATH", "/qemu/usr/lib/x86_64-linux-gnu:/qemu/lib/x86_64-linux-gnu",
                 "--setenv", "QEMU_MODULE_DIR", "/qemu/usr/lib/x86_64-linux-gnu/qemu"]
        qemu, firmware, data = ("/qemu" + path for path in (qemu, firmware, data))
    args += [qemu, "-L", data, "-bios", firmware, "-machine", "pc,accel=tcg", "-cpu", "max",
             "-m", "256", "-smp", "1", "-nodefaults", "-display", "none", "-monitor", "none",
             "-serial", "stdio", *network, "-no-reboot", "-boot", "order=a,strict=on",
             "-sandbox", "on,obsolete=deny,elevateprivileges=deny,spawn=deny,resourcecontrol=deny",
             "-drive", "if=floppy,unit=0,format=raw,readonly=on,file=/floppy.img",
             "-d", "in_asm", "-dfilter", "0x7c00..0x7dff", "-D", "/evidence/bios.trace"]
    start = time.monotonic()
    timed_out = False
    before_input = []
    with (out / "serial.bin").open("wb") as serial, (out / "qemu.stderr").open("wb") as stderr:
        with subprocess.Popen(args, stdin=subprocess.PIPE, stdout=serial, stderr=stderr) as vm:
            for key in (b"p", b"p", b"l"):
                try:
                    vm.wait(timeout=0.55)
                    break
                except subprocess.TimeoutExpired:
                    before_input.append((out / "serial.bin").read_bytes().count(b"GENESIS PONG"))
                    try:
                        vm.stdin.write(key)
                        vm.stdin.flush()
                    except BrokenPipeError:
                        break
            try:
                vm.wait(timeout=max(0.1, seconds - (time.monotonic() - start)))
            except subprocess.TimeoutExpired:
                timed_out = True
                vm.terminate()
                try:
                    vm.wait(timeout=1)
                except subprocess.TimeoutExpired:
                    vm.kill()
                    vm.wait()
    trace_path = out / "bios.trace"
    trace = trace_path.read_text(errors="replace") if trace_path.exists() else ""
    # QEMU 6.2 may print mnemonics without instruction bytes. With the
    # sole floppy attached, its signed entry and the filtered PC are evidence.
    signature = raw[510:512] == b"\x55\xaa"
    entry = signature and bool(re.search(r"(?m)^0x0*7c00:", trace))
    serial = (out / "serial.bin").read_bytes()
    replies = serial.count(b"GENESIS PONG")
    paced_replies = before_input == [0, 1, 2] and replies == 2
    infrastructure_ok = (timed_out or vm.returncode == 0) and trace_path.exists()
    row = {"image_sha256": sha256, "image_size": len(raw),
           "signature_55aa": signature, "bios_entry_trace": entry,
           "responses_before_each_input": before_input, "paced_liveness": paced_replies,
           "liveness_responses": replies, "network": "e1000 / restricted fixture" if fixture_dir else "none",
           "fixture_sha256": fixture_sha256, "ram_mib": 256,
           "highest_contiguous_level": ("L2" if entry and paced_replies else "L1" if entry else "L0")
           if infrastructure_ok else None, "infrastructure_ok": infrastructure_ok,
           "wall_seconds": round(time.monotonic() - start, 3), "wall_timeout_seconds": seconds,
           "timed_out": timed_out, "returncode": vm.returncode, "command": args}
    (out / "boot.json").write_text(json.dumps(row, indent=2) + "\n")
    return row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("out", type=Path)
    parser.add_argument("--runtime", type=Path)
    parser.add_argument("--seconds", type=int, default=4)
    parser.add_argument("--after-boot", type=Path)
    parser.add_argument("--approved-resource", type=Path)
    args = parser.parse_args()
    boot(args.image, args.out, args.runtime, args.seconds, args.after_boot, args.approved_resource)
