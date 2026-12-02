"""Install the pinned Windows Lean release inside this repository's cache."""

import hashlib
from pathlib import Path
import platform
import subprocess
import urllib.request
import zipfile


VERSION = "4.36.0"
ARCHIVE = f"lean-{VERSION}-windows.zip"
SHA256 = "5af5f955df6cfe37082d71c56c7d47fe620faa9f59e14b917b43976c08dc676b"
URL = f"https://github.com/leanprover/lean4/releases/download/v{VERSION}/{ARCHIVE}"
ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    if platform.system() != "Windows" or platform.machine().lower() not in ("amd64", "x86_64"):
        raise SystemExit("This installer is for Windows x64. On other systems install the pinned lean/lean-toolchain with elan; see docs/lean-verifier.md.")
    cache = ROOT / ".cache" / "lean"
    target = cache / f"lean-{VERSION}-windows"
    executable = target / "bin" / "lean.exe"
    if executable.is_file():
        subprocess.run([str(executable), "--version"], check=True)
        print(f"Already installed: {executable}")
        return
    if target.exists():
        raise SystemExit(f"Incomplete installation at {target}; preserve or move it before retrying.")
    cache.mkdir(parents=True, exist_ok=True)
    archive = cache / ARCHIVE
    if not archive.is_file():
        partial = cache / (ARCHIVE + ".partial")
        print(f"Downloading official Lean {VERSION} (about 849 MiB) into {cache}", flush=True)
        with urllib.request.urlopen(URL, timeout=60) as response, partial.open("wb") as output:
            while block := response.read(1024 * 1024):
                output.write(block)
        partial.replace(archive)
    with archive.open("rb") as saved:
        digest = hashlib.file_digest(saved, "sha256").hexdigest()
    if digest != SHA256:
        raise SystemExit(f"Checksum mismatch for {archive}; installation stopped.")
    print("Official release SHA256 matches. Extracting locally...", flush=True)
    with zipfile.ZipFile(archive) as bundle:
        for member in bundle.infolist():
            path = (cache / member.filename).resolve()
            if not path.is_relative_to(target.resolve()):
                raise SystemExit("Unexpected archive path; installation stopped.")
        bundle.extractall(cache)
    subprocess.run([str(executable), "--version"], check=True)
    print(f"Installed: {executable}")


if __name__ == "__main__":
    main()
