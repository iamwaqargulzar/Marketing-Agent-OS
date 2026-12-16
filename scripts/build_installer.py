#!/usr/bin/env python3
"""Create a deterministic, directly runnable ZIP from the generated package."""
from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path
import tempfile
import zipfile

ROOT = Path(__file__).resolve().parents[1]
BOOTSTRAP = b"""import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

with tempfile.TemporaryDirectory(prefix="maos-install-") as tmp:
    with zipfile.ZipFile(sys.argv[0]) as package:
        package.extractall(tmp)
    code = subprocess.call([sys.executable, str(Path(tmp) / "scripts/install.py"), *sys.argv[1:]])
sys.exit(code)
"""


def build(output: Path) -> None:
    files = [ROOT / name for name in ("LICENSE", "NOTICE.md", "VERSION", "catalog.json",
                                      "scripts/install.py", "install.sh", "install.ps1", "INSTALL.md")]
    for folder in ("skills", "THIRD_PARTY_LICENSES"):
        files.extend(p for p in (ROOT / folder).rglob("*")
                     if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        archive = Path(tmp) / "package.zip"
        with zipfile.ZipFile(archive, "w") as package:
            def add(name: str, data: bytes) -> None:
                entry = zipfile.ZipInfo(name)
                entry.create_system = 3
                entry.external_attr = (0o100755 if name == "install.sh" else 0o100644) << 16
                package.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)
            add("__main__.py", BOOTSTRAP)
            for path in sorted(files):
                add(path.relative_to(ROOT).as_posix(), path.read_bytes())
        os.replace(archive, output)


if __name__ == "__main__":
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / f"Marketing-Agent-OS-v{version}.zip")
    args = parser.parse_args()
    build(args.output)
    print(hashlib.sha256(args.output.read_bytes()).hexdigest(), args.output)
