"""Stage dist/MusicTools with an embedded Python 3.12 runtime for Inno Setup."""

from __future__ import annotations

import argparse
import shutil
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON_VERSION = "3.12.10"
EMBED_URL = f"https://www.python.org/ftp/python/{PYTHON_VERSION}/python-{PYTHON_VERSION}-embed-amd64.zip"


def download_embed(cache_dir: Path) -> Path:
    cache_dir.mkdir(parents=True, exist_ok=True)
    dest = cache_dir / f"python-{PYTHON_VERSION}-embed-amd64.zip"
    if dest.is_file() and dest.stat().st_size > 0:
        print(f"cache hit {dest.name}", flush=True)
        return dest
    print(f"download {EMBED_URL}", flush=True)
    req = urllib.request.Request(EMBED_URL, headers={"User-Agent": "music-tools-installer-builder"})
    with urllib.request.urlopen(req, timeout=120) as resp, dest.open("wb") as out:
        shutil.copyfileobj(resp, out)
    return dest


def stage(out_dir: Path, cache_dir: Path) -> None:
    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    embed_zip = download_embed(cache_dir)
    py_dir = out_dir / "python"
    py_dir.mkdir()
    with zipfile.ZipFile(embed_zip) as archive:
        archive.extractall(py_dir)

    # Enable site-packages and add the parent MusicTools folder so music_tools_installer imports cleanly.
    pth_files = sorted(py_dir.glob("python*._pth"))
    if pth_files:
        pth = pth_files[0]
        lines = [
            line.lstrip("#").strip() if line.strip() == "#import site" else line.rstrip()
            for line in pth.read_text(encoding="utf-8").splitlines()
        ]
        if ".." not in lines:
            lines.insert(1, "..")
        pth.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")

    shutil.copytree(
        ROOT / "music_tools_installer",
        out_dir / "music_tools_installer",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    shutil.copy2(ROOT / "catalog.example.json", out_dir / "catalog.example.json")
    shutil.copy2(ROOT / "run.bat", out_dir / "run.bat")
    shutil.copy2(ROOT / "run.bat", out_dir / "music-tools.cmd")
    print(f"staged {out_dir}", flush=True)


def main() -> int:
    parser = argparse.ArgumentParser(description="Stage Music Tools with embedded Python 3.12")
    parser.add_argument("--out", type=Path, default=ROOT / "dist" / "MusicTools")
    parser.add_argument("--cache", type=Path, default=ROOT / "dist" / "_cache")
    args = parser.parse_args()
    stage(args.out, args.cache)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
