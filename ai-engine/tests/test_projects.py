"""Regression checks for grouped, deterministic and honest recommendations."""

import json
import unittest
from importlib.resources import files

from doxa_engine.recommendation import list_projects, recommend


class ProjectTests(unittest.TestCase):
    def test_sample_returns_two_actionable_projects(self):
        docker, git = recommend(["docker", "git"], has_requirements=True)
        self.assertEqual(docker["skills"], ["docker"])
        self.assertIn("/health", docker["check"])
        self.assertEqual(git["skills"], ["git"])
        self.assertIn("git diff", " ".join(git["steps"]))
        self.assertIn("pull request", " ".join(git["evidence"]))
        self.assertEqual(recommend(["docker"], has_requirements=True), [docker])

    def test_related_skills_group_in_first_seen_order(self):
        plan = recommend(
            ["typescript", "sql", "react", "java", "oop", "react"],
            has_requirements=True,
        )
        self.assertEqual(
            [project["skills"] for project in plan],
            [["typescript", "react"], ["sql"], ["java", "oop"]],
        )
        # Do not claim all associated technologies are missing.
        self.assertEqual(recommend(["oop"], has_requirements=True)[0]["skills"], ["oop"])

    def test_no_requirements_is_not_full_coverage(self):
        self.assertEqual(recommend([], has_requirements=False), [])
        (stretch,) = recommend([], has_requirements=True)
        self.assertEqual(stretch["kind"], "stretch")
        self.assertEqual(stretch["skills"], [])

    def test_unknown_skills_do_not_disappear(self):
        plan = recommend(["new skill", "python", "other tool"], has_requirements=True)
        self.assertEqual(
            [item["kind"] for item in plan], ["unavailable", "project", "unavailable"]
        )
        self.assertEqual(plan[0]["skills"], ["new skill"])
        self.assertEqual(plan[0]["steps"], [])
        self.assertNotEqual(plan[0]["id"], plan[-1]["id"])

    def test_plan_mutation_does_not_affect_other_requests(self):
        plan = recommend(["sql"], has_requirements=True)
        plan[0]["steps"].clear()
        self.assertTrue(recommend(["sql"], has_requirements=True)[0]["steps"])

    def test_catalog_has_complete_projects_and_unique_ids(self):
        resource = files("doxa_engine.data").joinpath("project_catalog.json")
        catalog = json.loads(resource.read_text(encoding="utf-8"))
        self.assertEqual(list_projects(), catalog["projects"])
        self.assertTrue(all(p["kind"] == "project" for p in list_projects()))
        items = catalog["projects"] + [catalog["stretch"]]
        self.assertEqual(len({p["id"] for p in items}), len(items))
        for project in items:
            with self.subTest(project=project["id"]):
                for key in ("title", "why", "difficulty", "question", "check"):
                    self.assertTrue(project[key].strip())
                self.assertGreater(project["hours"], 0)
                self.assertGreaterEqual(len(project["steps"]), 2)
                for key in ("steps", "prerequisites", "evidence"):
                    self.assertTrue(project[key])
                    self.assertTrue(all(value.strip() for value in project[key]))
        required = {
            "python",
            "java",
            "oop",
            "dsa",
            "sql",
            "docker",
            "git",
            "react",
            "typescript",
            "machine learning",
            "nlp",
            "rag",
        }
        coverage = {s for p in catalog["projects"] for s in p["skills"]}
        self.assertFalse(required - coverage)
        aliases = files("doxa_engine.data").joinpath("skill_aliases.json")
        supported = set(json.loads(aliases.read_text(encoding="utf-8")))
        self.assertEqual(coverage, supported)
        for skill in coverage:
            (project,) = recommend([skill], has_requirements=True)
            self.assertEqual(project["kind"], "project")
            self.assertEqual(project["skills"], [skill])


if __name__ == "__main__":
    unittest.main()
