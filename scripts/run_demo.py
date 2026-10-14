"""Start the local demo on loopback; run from the project root."""
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

def main():
    return subprocess.call([
        sys.executable, "-m", "streamlit", "run", str(ROOT / "demo.py"),
        "--server.address=127.0.0.1",
    ], cwd=ROOT)

if __name__ == "__main__":
    raise SystemExit(main())
