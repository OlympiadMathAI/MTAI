"""Package only the code needed by Colab; never include keys, data, or weights."""

from pathlib import Path
import zipfile


ROOT = Path(__file__).resolve().parents[1]
FILES = (
    "README.md", "docs/training.md", "prepare_data.py", "prepare_soup.py", "solver_prompt.py",
    "train.py", "solve_local.py", "export_model.py", "soup.yaml",
    "requirements-soup.txt", "requirements-inference.txt",
)


def main() -> None:
    for name in FILES:
        if not (ROOT / name).is_file():
            raise FileNotFoundError(ROOT / name)
    destination = ROOT / "training-bundle.zip"
    with zipfile.ZipFile(destination, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in FILES:
            archive.write(ROOT / name, arcname=name)
    print(f"Created {destination} ({destination.stat().st_size:,} bytes; {len(FILES)} source files)")


if __name__ == "__main__":
    main()
