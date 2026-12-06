"""Minimal Bubblewrap mount and network namespace shared by experiment tools."""
import os
from pathlib import Path


def command():
    args = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv",
            "--ro-bind", "/usr", "/usr", "--dev", "/dev", "--proc", "/proc",
            "--tmpfs", "/tmp", "--setenv", "PATH", "/usr/bin:/bin", "--setenv", "HOME", "/tmp",
            "--setenv", "LC_ALL", "C.UTF-8", "--chdir", "/tmp"]
    for name in ("/bin", "/lib", "/lib64", "/sbin"):
        if os.path.islink(name):
            args.extend(["--symlink", os.readlink(name), name])
        elif Path(name).is_dir():
            args.extend(["--ro-bind", name, name])
    return args
