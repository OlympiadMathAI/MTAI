"""Check tracked Python/notebook syntax and embedded training source integrity."""

import ast
import base64
import hashlib
import io
import json
from pathlib import Path
import re
import subprocess
import zipfile

from build_training_bundle import FILES


ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    python_count = notebook_count = 0
    for name in filter(None, files):
        path = ROOT / name
        if path.suffix == ".py":
            ast.parse(path.read_text(encoding="utf-8-sig"), filename=name)
            python_count += 1
        if path.suffix == ".ipynb":
            notebook = json.loads(path.read_text(encoding="utf-8"))
            for index, cell in enumerate(notebook["cells"]):
                if cell["cell_type"] == "code":
                    assert cell.get("execution_count") is None, f"Saved execution count: {name}"
                    assert not cell.get("outputs"), f"Saved output: {name}"
                    ast.parse("".join(cell["source"]), filename=f"{name}:cell{index}")
            notebook_count += 1
    print(f"Syntax OK: {python_count} Python files; {notebook_count} clean notebooks.")
    notebook = json.loads((ROOT / "notebooks/train_soup_kaggle.ipynb").read_text(encoding="utf-8"))
    code = "\n".join("".join(cell["source"]) for cell in notebook["cells"] if cell["cell_type"] == "code")
    tree = ast.parse(code)
    values = [node.value.value for node in ast.walk(tree)
              if isinstance(node, ast.Assign) and isinstance(node.value, ast.Constant)
              and any(isinstance(target, ast.Name) and target.id == "BUNDLE_BASE64" for target in node.targets)]
    if len(values) != 1:
        raise ValueError("Expected one embedded training bundle")
    bundle = base64.b64decode(values[0], validate=True)
    digest = hashlib.sha256(bundle).hexdigest()
    if digest not in code:
        raise ValueError("Embedded training bundle checksum does not match notebook")
    with zipfile.ZipFile(io.BytesIO(bundle)) as archive:
        if sorted(archive.namelist()) != sorted(FILES):
            raise ValueError("Embedded bundle differs from the source allowlist")
        for name in FILES:
            if archive.read(name) != (ROOT / name).read_bytes():
                raise ValueError(f"Stale notebook source: {name}; rebuild the Kaggle notebook")
    print(f"Embedded bundle OK: {len(FILES)} files exactly match source.")


if __name__ == "__main__":
    main()
