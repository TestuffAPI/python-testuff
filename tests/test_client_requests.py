import unittest
from unittest.mock import patch, MagicMock

from testuff.client import TestuffClient
from testuff.models import Label, Step, Test


def _response(data, status_code=200):
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = data
    response.raise_for_status.return_value = None
    return response


class TestClientRequests(unittest.TestCase):
    """Tests of the requests that the client sends - they do not need a server."""

    def setUp(self):
        self.client = TestuffClient(email="user@testuff.com", password="secret",
                                    base_url="https://service2.testuff.com")

    @patch("testuff.client.requests.get")
    def test_get_filters_the_query_parameters(self, mock_get):
        mock_get.return_value = _response({"meta": {"total_count": 0, "next": None}, "objects": []})
        list(self.client.get(Test, branch="b1", summary="s", unknown_param="x"))
        args, kwargs = mock_get.call_args
        self.assertEqual(args[0], "https://service2.testuff.com/api/v0/test/")
        self.assertEqual(kwargs["params"], {"branch": "b1", "summary": "s"})
        self.assertEqual(kwargs["headers"]["Accept"], "application/json")

    @patch("testuff.client.requests.get")
    def test_get_by_id_returns_none_when_not_found(self, mock_get):
        mock_get.return_value = _response({}, status_code=404)
        self.assertIsNone(self.client.get_by_id(Test, "missing"))

    @patch("testuff.client.requests.post")
    def test_add_sends_the_fields_of_the_api(self, mock_post):
        mock_post.return_value = _response({"id": "t1", "summary": "s", "suite_id": "su1"})
        test = self.client.add(Test, suite_id="su1", summary="s",
                                custom_fields={"environment": "staging"},
                                labels=[Label(name="smoke"), "regression"],
                                steps=[Step(description="d", expected="e")])
        args, kwargs = mock_post.call_args
        self.assertEqual(args[0], "https://service2.testuff.com/api/v0/test/")
        body = kwargs["json"]
        self.assertEqual(body["suite_id"], "su1")
        self.assertEqual(body["summary"], "s")
        # the name of the field in the API is "customFields"
        self.assertEqual(body["customFields"], {"environment": "staging"})
        # the labels are sent as a list of names
        self.assertEqual(body["labels"], ["smoke", "regression"])
        # the steps are sent as a list of objects
        self.assertEqual(body["steps"][0]["description"], "d")
        self.assertEqual(test.id, "t1")

    @patch("testuff.client.requests.put")
    def test_save_sends_the_fields_of_the_api(self, mock_put):
        mock_put.return_value = _response({"id": "t1", "summary": "new summary", "suite_id": "su1"})
        test = self.client.save(Test, "t1", summary="new summary")
        args, kwargs = mock_put.call_args
        self.assertEqual(args[0], "https://service2.testuff.com/api/v0/test/t1/")
        self.assertEqual(kwargs["json"], {"summary": "new summary"})
        self.assertEqual(test.summary, "new summary")

    @patch("testuff.client.requests.delete")
    def test_delete(self, mock_delete):
        mock_delete.return_value = _response({}, status_code=204)
        self.assertTrue(self.client.delete(Test, "t1"))
        args, kwargs = mock_delete.call_args
        self.assertEqual(args[0], "https://service2.testuff.com/api/v0/test/t1/")

    @patch("testuff.client.requests.get")
    def test_get_lab_summary(self, mock_get):
        mock_get.return_value = _response({
            "id": "l1", "name": "Sprint 42", "product_version": "4.2.0",
            "testers": [{"id": "u1", "name": "Ariel", "passed": 24}],
        })
        summary = self.client.get_lab_summary("l1")
        args, kwargs = mock_get.call_args
        self.assertEqual(args[0], "https://service2.testuff.com/api/v0/lab_summary/l1/")
        self.assertEqual(summary.name, "Sprint 42")
        self.assertEqual(summary.testers[0].passed, 24)

    @patch("testuff.client.requests.post")
    def test_add_automation(self, mock_post):
        mock_post.return_value = _response({"id": "r1", "test_id": "t1", "status": "passed"})
        run = self.client.add_automation("TOKEN", branch_id="b1", name="new test", status="passed")
        args, kwargs = mock_post.call_args
        self.assertEqual(args[0], "https://service2.testuff.com/api/v0/testone/?token=TOKEN")
        self.assertEqual(kwargs["json"]["branch_id"], "b1")
        self.assertEqual(run.status, "passed")

    @patch("testuff.client.requests.post")
    def test_get_token(self, mock_post):
        mock_post.return_value = _response({"token": "TOKEN"})
        self.assertEqual(self.client.get_token(), "TOKEN")
        args, kwargs = mock_post.call_args
        self.assertEqual(args[0], "https://service2.testuff.com/api/v0/login/")
        self.assertEqual(kwargs["json"], {"login": "user@testuff.com", "password": "secret"})


if __name__ == "__main__":
    unittest.main()
