
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def main():
    (ROOT / "index").mkdir(exist_ok=True)

    subprocess.check_call(
        [sys.executable, "-m", "app.build_index"],
        cwd=ROOT
    )

    print("Index built successfully!")

if __name__ == "__main__":
    main()
