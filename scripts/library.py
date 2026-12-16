#!/usr/bin/env python3
"""Discover and launch the installed Marketing Agent OS source tools."""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import subprocess
import sys
import tarfile
import tempfile
import venv

ROOT = Path(__file__).resolve().parents[1]
if not (ROOT / "references/runtime.json").is_file():
    ROOT = ROOT / "skills/marketing-os"

INTERPRETERS = {".py": "python", ".js": "node", ".mjs": "node", ".cjs": "node",
                ".sh": "bash", ".ps1": "pwsh"}


def interpreter(name: str) -> str | None:
    path = PurePosixPath(name)
    if any(p in {"tests", "evals", ".github", "__pycache__"} for p in path.parts):
        return None
    if path.parent == PurePosixPath("scripts") and not path.suffix:
        return "bash"
    return INTERPRETERS.get(path.suffix)


def checked_archive(source: str, record: dict) -> tarfile.TarFile:
    data = (ROOT / "assets" / f"{source}.tar.bz2").read_bytes()
    if hashlib.sha256(data).hexdigest() != record["sha256"]:
        raise ValueError(f"{source} archive checksum mismatch. Reinstall the package.")
    return tarfile.open(fileobj=io.BytesIO(data), mode="r:bz2")


def entries(archive: tarfile.TarFile, count: int) -> dict:
    files = {}
    for member in archive:
        name = member.name
        path = PurePosixPath(name)
        if (not name or path.is_absolute() or path.as_posix() != name
                or ".." in path.parts or name in files or "\\" in name or ":" in name):
            raise ValueError(f"Invalid archive path {name!r}")
        # Historical marketing snapshot has one in-tree documentation link.
        if not member.isfile() and not (member.issym() and name == "CLAUDE.md"
                                        and member.linkname == "AGENTS.md"):
            raise ValueError(f"Unsupported archive member {name!r}")
        files[name] = member
    if len(files) != count:
        raise ValueError("Archive inventory differs from its release record")
    return files


def materialize(archive: tarfile.TarFile, files: dict, destination: Path) -> None:
    # Only write regular files in a new private root. No tar extraction filters
    # or symlink privileges required. Materialize the historical doc link as text.
    destination.mkdir(mode=0o700)
    for name, member in files.items():
        path = destination / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if member.issym():
            member = files[member.linkname]
        with path.open("xb") as stream:
            shutil.copyfileobj(archive.extractfile(member), stream)
        path.chmod(0o700 if member.mode & 0o111 else 0o600)


def environment(source: str, record: dict) -> Path:
    home = Path(os.environ.get("MAOS_ENV_HOME", Path.home() / ".local/share/marketing-agent-os"))
    return home.resolve() / f"{source}-{record['commit'][:12]}-py{sys.version_info.major}.{sys.version_info.minor}"


def python_bin(directory: Path) -> Path:
    return directory / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def setup(source: str, record: dict, root: Path) -> None:
    requirements = root / "requirements.txt"
    if not requirements.is_file():
        raise ValueError("No Python requirements for this source")
    target = environment(source, record)
    if (target / ".ready").exists():
        print(target)
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.mkdir(mode=0o700)
    try:
        venv.EnvBuilder(with_pip=True).create(target)
        python = str(python_bin(target))
        subprocess.run([python, "-m", "pip", "install", "-r", str(requirements),
                        "soupsieve>=4.0"], cwd=root, check=True)
        subprocess.run([python, "-m", "pip", "check"], check=True)
        (target / ".ready").touch()
    except BaseException:
        shutil.rmtree(target)
        raise
    print(target)


def launch(source: str, record: dict, root: Path, name: str, args: list[str],
           source_cwd: bool) -> int:
    program = interpreter(name)
    if not program:
        raise ValueError("This resource is not a launchable tool")
    env = os.environ.copy()
    if program == "python":
        target = environment(source, record)
        if (target / ".ready").is_file():
            binary = python_bin(target)
            env["VIRTUAL_ENV"] = str(target)
            env["PATH"] = str(binary.parent) + os.pathsep + env.get("PATH", "")
            program = str(binary)
        else:
            program = sys.executable
        env["PYTHONDONTWRITEBYTECODE"] = "1"
    else:
        program = shutil.which(program) or (shutil.which("powershell") if program == "pwsh" else None)
        if not program:
            raise ValueError(f"Missing interpreter for {name}: {interpreter(name)}")
    prefix = ["-NoProfile", "-File"] if name.endswith(".ps1") else []
    result = subprocess.run([program, *prefix, str(root / name), *args],
                            cwd=root if source_cwd else None, env=env)
    return result.returncode


def main() -> int:
    records = json.loads((ROOT / "references/runtime.json").read_text(encoding="utf-8"))
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    commands = parser.add_subparsers(dest="command", required=True)
    for cmd in ("list", "verify", "read", "run", "setup", "export"):
        sub = commands.add_parser(cmd, allow_abbrev=False)
        if cmd in {"run", "setup", "export"}:
            sub.add_argument("--approved", action="store_true", required=True,
                             help="Confirm explicit authorization for this exact action.")
        if cmd in {"list", "verify"}:
            sub.add_argument("source", choices=sorted(records), nargs="?")
        else:
            sub.add_argument("source", choices=sorted(records))
        if cmd == "list":
            sub.add_argument("--tools", action="store_true")
            sub.add_argument("--find", default="")
        if cmd in {"run", "read"}:
            sub.add_argument("path")
        if cmd == "run":
            sub.add_argument("--source-cwd", action="store_true",
                             help="Use the temporary source directory as the working directory.")
            sub.add_argument("args", nargs=argparse.REMAINDER)
        if cmd == "export":
            sub.add_argument("destination", type=Path)
    args = parser.parse_args()
    for source in [args.source] if args.source else records:
        record = records[source]
        with checked_archive(source, record) as archive:
            files = entries(archive, record["file_count"])
            if args.command == "verify":
                print(f"{source} {record['commit']} {len(files)} files OK")
            elif args.command == "list":
                for name in files:
                    if args.tools and not interpreter(name):
                        continue
                    if args.find.casefold() in name.casefold():
                        print(f"{source} {name}")
            elif args.command == "export":
                materialize(archive, files, args.destination)
            else:
                if args.command != "setup" and args.path not in files:
                    raise ValueError("Choose an exact file path from list")
                if args.command == "read":
                    sys.stdout.buffer.write(archive.extractfile(files[args.path]).read())
                    return 0
                if record["source"] in {"source-b", "source-c"} and sys.version_info < (3, 11, 5):
                    raise ValueError("Use Python 3.11.5 or later for SEO and GEO runtimes")
                with tempfile.TemporaryDirectory(prefix="maos-") as tmp:
                    # Node resolves import.meta.url through symlinks but keeps
                    # argv[1] as supplied. macOS /var is a common example.
                    root = Path(tmp).resolve() / source
                    materialize(archive, files, root)
                    if args.command == "setup":
                        setup(source, record, root)
                    else:
                        return launch(source, record, root, args.path, args.args, args.source_cwd)
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, tarfile.TarError, subprocess.CalledProcessError) as exc:
        print(f"Library error: {exc}", file=sys.stderr)
        sys.exit(2)
