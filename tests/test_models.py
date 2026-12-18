import unittest

from testuff.models import (
    Attachment,
    Defect,
    Label,
    Lab,
    LabSummary,
    Requirement,
    Run,
    Step,
    Suite,
    Test,
)


class TestModels(unittest.TestCase):
    """Tests of the models of the API - they do not need a server."""

    def test_test_from_dict(self):
        data = {
            "id": "t1",
            "summary": "Verify login",
            "suite_id": "s1",
            "status": "passed",
            "test_category": "Smoke",
            "customFields": {"environment": "staging"},
            "labels": [{"id": "l1", "name": "smoke"}],
            "steps": [{"id": "st1", "position": 1, "description": "d", "expected": "e"}],
            "attachments": [{"id": "a1", "filename": "shot.png", "url": "http://x/shot.png"}],
        }
        test = Test.from_dict(data)
        self.assertEqual(test.id, "t1")
        self.assertEqual(test.summary, "Verify login")
        self.assertEqual(test.status, "passed")
        self.assertEqual(test.test_category, "Smoke")
        # the name of the field of the API is "customFields"
        self.assertEqual(test.custom_fields, {"environment": "staging"})
        # the nested objects are converted to their model
        self.assertIsInstance(test.labels[0], Label)
        self.assertEqual(test.labels[0].name, "smoke")
        self.assertIsInstance(test.steps[0], Step)
        self.assertEqual(test.steps[0].description, "d")
        self.assertIsInstance(test.attachments[0], Attachment)
        self.assertEqual(test.attachments[0].filename, "shot.png")
        # the server sends the name of the file as "filename"
        self.assertEqual(test.attachments[0].name, "shot.png")

    def test_defaults_are_kept(self):
        """The fields that were not sent by the server keep their default value."""
        test = Test.from_dict({"id": "t1", "summary": "s", "suite_id": "s1"})
        self.assertEqual(test.priority, 2)
        self.assertEqual(test.comments, 0)

    def test_run_from_dict(self):
        run = Run.from_dict({
            "id": "r1",
            "test_id": "t1",
            "user_id": "u1",
            "status": "passed",
            "run_date": "2026-12-18T10:00:00",
            "lab": {"id": "l1", "name": "Sprint 42"},
        })
        self.assertEqual(run.status, "passed")
        self.assertEqual(run.test_id, "t1")
        self.assertEqual(run.lab["name"], "Sprint 42")

    def test_defect_from_dict(self):
        defect = Defect.from_dict({
            "id": "d1",
            "summary": "500 error",
            "description": "Reproduced on staging",
            "severity": "high",
            "labels": [{"id": "l1", "name": "regression"}],
        })
        self.assertEqual(defect.severity, "high")
        self.assertEqual(defect.labels[0].name, "regression")
        self.assertEqual(defect.comments, 0)

    def test_requirement_from_dict(self):
        req = Requirement.from_dict({
            "id": "r1",
            "name": "SSO Login",
            "branch_id": "b1",
            "full_name": "Authentication -> SSO Login",
            "total": 10,
            "passed": 7,
        })
        self.assertEqual(req.full_name, "Authentication -> SSO Login")
        self.assertEqual(req.total, 10)
        self.assertEqual(req.passed, 7)

    def test_suite_from_dict(self):
        suite = Suite.from_dict({
            "id": "s1",
            "name": "Authentication",
            "branch_id": "b1",
            "full_path": "Web App -> Authentication",
            "level": 1,
        })
        self.assertEqual(suite.full_path, "Web App -> Authentication")
        self.assertEqual(suite.level, 1)

    def test_lab_from_dict(self):
        lab = Lab.from_dict({
            "id": "l1",
            "name": "Sprint 42 Regression",
            "branch_id": "b1",
            "archived": False,
            "product_version": "4.2.0",
        })
        self.assertEqual(lab.product_version, "4.2.0")
        self.assertEqual(lab.archived, False)

    def test_lab_summary_from_dict(self):
        summary = LabSummary.from_dict({
            "id": "l1",
            "name": "Sprint 42 Regression",
            "product_version": "4.2.0",
            "testers": [{"id": "u1", "name": "Ariel", "passed": 24, "failed": 2}],
        })
        self.assertEqual(summary.name, "Sprint 42 Regression")
        self.assertEqual(summary.testers[0].name, "Ariel")
        self.assertEqual(summary.testers[0].passed, 24)

    def test_api_field_names(self):
        """The names of the fields of the API are used in the requests."""
        self.assertEqual(Test.api_field_name("custom_fields"), "customFields")
        self.assertEqual(Test.api_field_name("summary"), "summary")
        self.assertEqual(Run.api_field_name("custom_fields"), "customFields")


if __name__ == "__main__":
    unittest.main()
