"""Type-check the importable layout that setuptools builds from the starter tree."""

import os
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    # Editable installs use import hooks mypy cannot follow. Check the real distribution.
    with TemporaryDirectory() as target:
        subprocess.run(
            [
                sys.executable,
                "-m",
                "pip",
                "install",
                "--quiet",
                "--disable-pip-version-check",
                "--no-deps",
                "--target",
                target,
                "./ai-engine",
            ],
            cwd=ROOT,
            check=True,
        )
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "mypy",
                str(Path(target) / "doxa_engine"),
                "backend/python-api/app",
                "backend/python-api/tests",
                "ai-engine/tests",
                "ai-engine/training",
                "tests/integration",
                "scripts",
            ],
            cwd=ROOT,
            env={**os.environ, "MYPYPATH": target},
        )
        sys.exit(result.returncode)


if __name__ == "__main__":
    main()
