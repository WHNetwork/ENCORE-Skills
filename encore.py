"""Repository-local CLI: python encore.py --help (no installation required)."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from encore.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
