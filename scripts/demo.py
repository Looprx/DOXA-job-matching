"""Run the original comma-separated comparison without installing packages."""

import json
import runpy
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests" / "fixtures"


def main() -> None:
    # The starter's hyphenated entry point is a file, not an import name.
    compare = runpy.run_path(str(ROOT / "ai-engine/skill-gap/compare.py"))["compare"]
    required = (FIXTURES / "job.txt").read_text(encoding="utf-8")
    candidate = (FIXTURES / "resume.txt").read_text(encoding="utf-8")
    print(json.dumps(compare(required, candidate)))


if __name__ == "__main__":
    main()
