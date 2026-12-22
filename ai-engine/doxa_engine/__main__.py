"""Run the same free-text workflow as the web app against two local files."""

import argparse
import json
from pathlib import Path

from .analysis import analyze


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("resume", type=Path)
    parser.add_argument("job", type=Path)
    args = parser.parse_args()
    report = analyze(
        args.resume.read_text(encoding="utf-8-sig"), args.job.read_text(encoding="utf-8-sig")
    )
    # Snippets belong in the interactive session, never in terminal logs.
    report.pop("evidence")
    report.pop("display_names")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
