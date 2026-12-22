"""Exercise local extraction without accounts, networking or example résumés."""

import unittest

from doxa_engine.parser import canonicalize, catalog, display_name, extract_job, extract_resume


class VocabularyTests(unittest.TestCase):
    def test_every_display_name_round_trips(self):
        for key, name in catalog().items():
            with self.subTest(skill=key):
                self.assertEqual(canonicalize(name), key)
                self.assertEqual(canonicalize(key), key)
                self.assertEqual(display_name(key), name)
                self.assertEqual(extract_resume(name)["skills"], [key])

    def test_custom_corrections(self):
        self.assertEqual(canonicalize("  Js "), "javascript")
        self.assertEqual(display_name("js"), "JavaScript")
        self.assertEqual(canonicalize("   Example  TOOL \n"), "example tool")
        self.assertEqual(display_name("example tool"), "example tool")

    def test_boundaries_and_aliases(self):
        result = extract_resume("JavaScript JS js; NoSQL, C++, C#, Node.js. GitHub.")
        self.assertEqual(
            result["skills"], ["c#", "c++", "github", "javascript", "node.js", "nosql"]
        )
        self.assertEqual(set(result["skills"]), set(result["evidence"]))
        self.assertNotIn("java", result["skills"])
        self.assertNotIn("sql", result["skills"])
        self.assertNotIn("c", result["skills"])

    def test_unicode_spacing_and_punctuation(self):
        result = extract_resume("Ｃ, C++17 / C# | .NET, Spring  Boot,   machine‑learning, ML")
        self.assertEqual(
            result["skills"], [".net", "c", "c#", "c++", "machine learning", "spring boot"]
        )

    def test_ambiguous_short_tokens_and_simple_negations(self):
        prose = extract_resume("Grade C, R&D, go home for a rest. No experience with Docker.")
        self.assertEqual(prose["skills"], [])
        self.assertTrue(prose["warnings"])
        skills = extract_resume("Built an API in Go. Used C and R.")
        self.assertEqual(skills["skills"], ["c", "go", "r"])
        self.assertEqual(extract_resume("c / C++ / C#")["skills"], ["c", "c#", "c++"])

    def test_evidence_is_bounded_and_does_not_repeat(self):
        line = "other " * 1800 + "Java " + "other " * 1800 + "Java"
        result = extract_resume(line)
        self.assertEqual(result["skills"], ["java"])
        quote = result["evidence"]["java"]
        self.assertIn("Java", quote)
        self.assertLessEqual(len(quote), 120)
        self.assertTrue(quote.startswith("…") and quote.endswith("…"))
        self.assertEqual(extract_resume("other text")["evidence"], {})

    def test_links_and_email_are_not_skill_evidence(self):
        result = extract_resume("java@example.test https://example.test/python SQL")
        self.assertEqual(result["skills"], ["sql"])
        self.assertEqual(result["evidence"]["sql"], "SQL")


class JobParserTests(unittest.TestCase):
    def test_sample(self):
        result = extract_job("Required: Python, SQL, Docker, Git")
        self.assertEqual(result["required"], ["docker", "git", "python", "sql"])
        self.assertFalse(result["preferred"])
        self.assertFalse(result["draft"])
        self.assertFalse(result["warnings"])

    def test_headings_and_bullets(self):
        result = extract_job(
            "We use React.\n**Required skills:**\n- SQL\n- Python\n"
            "### Nice-to-have\n- Git\n- Docker\nBenefits:\nFree Java classes"
        )
        self.assertEqual(result["required"], ["python", "sql"])
        self.assertEqual(result["preferred"], ["docker", "git"])
        self.assertNotIn("java", result["evidence"])
        self.assertNotIn("react", result["evidence"])
        self.assertTrue(result["warnings"])

    def test_same_line_roles_and_local_qualifiers(self):
        for text in (
            "Must-have: SQL, Python; Preferred qualifications: Git",
            "Requirements: SQL, Python Preferred: Git",
            "Required: SQL, Git (preferred), Python",
            "Skills required: SQL, Python. Optional: Git",
            "Python, SQL are required. Git is optional.",
            "Python, SQL required. Git preferred.",
            "Must have Python and SQL. Nice to have Git.",
        ):
            with self.subTest(text=text):
                result = extract_job(text)
                self.assertEqual(result["required"], ["python", "sql"])
                self.assertEqual(result["preferred"], ["git"])
                self.assertIn("Git", result["evidence"]["git"])
                self.assertFalse(result["draft"])

    def test_conflict_preserves_required_evidence(self):
        result = extract_job("Preferred: JS, Git\nRequired: JavaScript")
        self.assertEqual(result["required"], ["javascript"])
        self.assertEqual(result["preferred"], ["git"])
        self.assertEqual(result["evidence"]["javascript"], "JavaScript")
        self.assertTrue(result["warnings"])

    def test_unlabelled_skills_are_a_draft(self):
        for text in ("Python, Java", "Java and Python. Bonus: Git"):
            with self.subTest(text=text):
                result = extract_job(text)
                self.assertTrue(result["draft"])
                self.assertEqual(result["required"], ["java", "python"])
                self.assertTrue(result["warnings"])
                self.assertFalse(extract_job(text, include_guidance=False)["warnings"])

    def test_no_recognized_requirements(self):
        for text in ("Preferred: SQL", "Work with our team", "Docker is not required."):
            with self.subTest(text=text):
                result = extract_job(text)
                self.assertEqual(result["required"], [])
                self.assertTrue(result["warnings"])

    def test_unknown_terms_are_flagged_without_echoing_them(self):
        result = extract_job("Required:\n- Python\n- UnlistedTool", include_guidance=False)
        self.assertEqual(result["required"], ["python"])
        self.assertTrue(result["warnings"])
        self.assertNotIn("UnlistedTool", str(result["warnings"]))


if __name__ == "__main__":
    unittest.main()
