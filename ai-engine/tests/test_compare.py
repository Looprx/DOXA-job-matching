"""Check the public file entry point even without a virtual environment."""

import runpy
import unittest
from pathlib import Path

ENGINE = Path(__file__).resolve().parents[1]
compare = runpy.run_path(str(ENGINE / "skill-gap/compare.py"))["compare"]


class CompareTests(unittest.TestCase):
    def test_normalization_and_duplicates(self):
        self.assertEqual(
            compare([" SQL ", "python", "", "Python", "ß", "  "], [" Sql", "ss", "SS"]),
            {"matched": ["sql", "ss"], "missing": ["python"], "coverage_percent": 66.7},
        )

    def test_no_requirements(self):
        self.assertEqual(
            compare(" , ", "Git"),
            {"matched": [], "missing": [], "coverage_percent": None},
        )

    def test_no_candidate_skills(self):
        self.assertEqual(
            compare(["SQL", "Git"], []),
            {"matched": [], "missing": ["git", "sql"], "coverage_percent": 0.0},
        )

    def test_baseline(self):
        fixtures = ENGINE.parent / "tests/fixtures"
        self.assertEqual(
            compare(
                (fixtures / "job.txt").read_text(encoding="utf-8"),
                (fixtures / "resume.txt").read_text(encoding="utf-8"),
            ),
            {
                "matched": ["python", "sql"],
                "missing": ["docker", "git"],
                "coverage_percent": 50.0,
            },
        )


if __name__ == "__main__":
    unittest.main()
