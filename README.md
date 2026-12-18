# python-testuff

Python SDK for the [Testuff API](https://app.testuff.com/api/index.html).

The SDK implements the API that is described in the API help page
(`static/app/source/api/api.yaml` of the web client). All the requests and all
the responses of the API use **JSON**.

## Features

- Easy integration with Testuff API using Python
- Handles authentication via Basic Authentication
- Models for all the resources of the API (tests, tasks, defects, requirements, suites, labs)
- Simple access methods for API rest requests
- Automatic pagination of the list requests

## Contributions

This repository does not accept direct code contributions.  
Please report bugs and feature requests using the GitHub Issues tab.

## Installation

pip install git+https://github.com/TestuffAPI/python-testuff.git

## Quick Start

After installing the package, run this script to verify installation and basic functionality:

```python
from testuff.client import TestuffClient
from testuff.models import Test

# Initialize client (replace with actual parameters)
client = TestuffClient(email="LOGIN", password="PASSWORD", base_url="https://service2.testuff.com")

# Example: fetch Test instance (adjust per your API)
tests = client.get(Test)
try:
    first_test = next(tests)
except StopIteration:
    print("No tests found")
else:
    print("At least one test found")
    print(first_test)
```

The base url of the service is the url of your service - the number of the
service (the `X`) is shown in the API tab of the Settings window of Testuff
(`https://serviceX.testuff.com`).

## Public Methods for TestuffClient

| Method | Description |
|---|---|
| `get_token(self)` | Returns the automation token of the user |
| `get_by_id(self, model_cls, id)` | Returns a single object (`None` if it does not exist) |
| `get(self, model_cls, **params)` | Returns the objects that match the filters (a generator) |
| `add(self, model_cls, **params)` | Creates a new object |
| `add_automation(self, token, **params)` | Reports the result of a test that was executed by an automation tool |
| `save(self, model_cls, id, **params)` | Updates an existing object |
| `delete(self, model_cls, id)` | Deletes an existing object |
| `get_lab_summary(self, lab_id)` | Returns the summary of a lab - the statistics of its testers |

## Public Objects in Testuff SDK

| Object | API endpoint | Description |
|---|---|---|
| `Test` | `/api/v0/test/` | Test script details |
| `Run` | `/api/v0/run/` | Task - the execution instance of a test |
| `Defect` | `/api/v0/defect/` | Defect details |
| `Requirement` | `/api/v0/req/` | Requirement details |
| `Suite` | `/api/v0/suite/` | Suite details |
| `Lab` | `/api/v0/lab/` | Lab details |
| `LabSummary` | `/api/v0/lab_summary/` | The statistics of the testers of a lab |
| `Tester` | | The statistics of a tester in the summary of a lab |
| `Attachment` | | A file that is attached to a test, a task, a defect or a requirement |
| `Label` | | A label of a project |
| `Step` | | A step of a test or of a task |
| `Project` | `/api/v0/project/` | Project details |
| `Branch` | `/api/v0/branch/` | Branch details |
| `User` | `/api/v0/user/` | User details |

## Hierarchy for test collections

- Project: Includes list of Branches
- Branch: Includes list of Suites, Labs, Requirements
- Suite: Includes list of Tests
- Requirement: Includes list of Tests
- Lab: Includes list of Runs

### Using `print_help()` Method

Each model class in this SDK provides a class method named `print_help()` that prints a summary of valid fields for initialization and allowed query parameters. This method is useful to explore model properties without browsing external documentation.

Example usage:
```python
#This method helps in interactive exploration and debugging of data classes.
from testuff.models import Test

Test.print_help()
```

Expected output:
```
Test

Valid fields for Query:
id, suite, branch, req, lab, automation_id, summary, summary_contains, test_category, test_category_contains, priority, last_run_status, labels_name, create_date_gt, update_date_gt, update_user_id, create_user_id

Valid fields for initialization:
  suite_id (required) : str
  summary (required) : str
  id (optional) : str
  preconditions (optional) : str
  steps (optional) : List
  automation_id (optional) : str
  dependent_on_test_id (optional) : str
  estimated_time (optional) : str
  actual_time (optional) : str
  priority (optional) : int
  softlink_of_test_id (optional) : str
  status (optional) : str
  test_category (optional) : str
  labels (optional) : List
  attachments (optional) : List
  custom_fields (optional) : Dict
  rtl (optional) : bool
```

## Code samples

All the samples are also available in the [samples](samples) folder.

### Get the list of the tests of a branch

```python
from testuff.client import TestuffClient
from testuff.models import Test

client = TestuffClient(email="USERNAME", password="PASSWORD",
                        base_url="https://service2.testuff.com")

for test in client.get(Test, branch="b1234567890", last_run_status="passed"):
    print(test.id, test.summary, test.status)
```

### Get a single test

```python
test = client.get_by_id(Test, "00007d226b156d682184521a499a2163")
print(test.summary, test.estimated_time)
for step in test.steps or []:
    print(step.position, step.description, step.expected)
```

### Create a test

```python
test = client.add(
    Test,
    suite_id="32772e705dfdfbaec65c70e6afde71cf",
    summary="Verify login with valid credentials",
    preconditions="User account exists and is active.",
    estimated_time="00:01:00",
    priority=2,
    status="approved",
    test_category="Regression",
    labels=["smoke", "regression"],
    steps=[
        {"position": 1, "description": "Enter valid email and password", "expected": "User is logged in"},
    ],
)
print(test.id)
```

### Update a test

```python
test = client.save(Test, test.id, summary="New summary", test_category="Smoke")
print(test.summary)
```

### Delete a test

```python
client.delete(Test, test.id)
```

### Report the result of a test that was executed by an automation tool

```python
token = client.get_token()
run = client.add_automation(
    token,
    branch_id="b1234567890",
    name="Login with valid credentials",
    status="passed",           # passed, blocked or failed
    lab_name="Automation->Selenium",
    seconds=12,
    comment="Passed on Chrome 131 headless",
)
print(run.id, run.status)
```

### Get the summary of a lab

```python
summary = client.get_lab_summary("lab9988")
print(summary.name, summary.product_version)
for tester in summary.testers or []:
    print(tester.name, tester.passed, tester.failed)
```

### Get the tasks of a lab

```python
from testuff.models import Run

for run in client.get(Run, lab="lab9988", run_date_gte="2026-12-01"):
    print(run.id, run.summary, run.status, run.user_name)
```

## Notes

- The protocol of the API is JSON - the requests send JSON and the responses
  are JSON. The names of the fields of the models are the names of the fields
  of the API, so no conversion is needed.
- The list requests are paginated - the client follows the pages of the
  results automatically.
- The exceptions of the `requests` library are raised when the server returns
  an error (`raise_for_status()`), so the failures can be handled with
  `try/except`.
- Every request has a timeout of 30 seconds. It can be changed when the client
  is created: `TestuffClient(email, password, base_url, timeout=60)`.

## The JSON responses

All the responses of the API are JSON. A list request returns the pagination
metadata and the objects:

```json
{
  "meta": {
    "limit": 30,
    "offset": 0,
    "next": null,
    "previous": null,
    "total_count": 1
  },
  "objects": [
    {
      "id": "00007d226b156d682184521a499a2163",
      "summary": "Verify login with valid credentials",
      "suite_id": "32772e705dfdfbaec65c70e6afde71cf",
      "suite_name": "Authentication",
      "branch_id": "23a97b231e0dba3c5842d66f8719d48b",
      "preconditions": "User account exists and is active.",
      "status": "approved",
      "priority": 2,
      "test_category": "Smoke",
      "estimated_time": "00:01:00",
      "actual_time": null,
      "numbering": 1161,
      "position_in_suite": 5,
      "comments": 0,
      "last_run_status": "not run",
      "last_run_date": null,
      "last_actual_time": null,
      "last_run_user_id": null,
      "last_run_user_name": null,
      "softlink_of_test_id": null,
      "dependent_on_test_id": null,
      "automation_id": "32lfn6d7zynzhxcm3cifohru5nj6gt7c",
      "rtl": false,
      "create_date": "2026-12-18T08:12:03",
      "create_user_id": "xx7aqgr4x5j5qcvhoiq5p73gesx7zzol",
      "create_user_name": "Joe Smith",
      "update_date": "2026-12-18T08:12:03",
      "update_user_id": "xx7aqgr4x5j5qcvhoiq5p73gesx7zzol",
      "update_user_name": "Joe Smith",
      "resource_uri": "/api/v0/test/00007d226b156d682184521a499a2163/",
      "labels": [
        {
          "id": "l1a2b3c4d5e6f7g8h9i0",
          "name": "smoke"
        }
      ],
      "steps": [
        {
          "id": "vol3f3qxyyuas2xhxd6w7ukemp25rpmb",
          "position": 1,
          "description": "Enter valid email and password, then click Login.",
          "expected": "User is redirected to the dashboard.",
          "test_id": "00007d226b156d682184521a499a2163"
        }
      ],
      "attachments": [
        {
          "id": "7jqfaijzbev7hkqdeeereqn2jrvnezqu",
          "name": "screenshot.png",
          "url": "https://service2.testuff.com/attachments/screenshot.png"
        }
      ],
      "customFields": {
        "environment": "staging",
        "browser_version": "131"
      }
    }
  ]
}
```

A request for a single object returns the object itself:

```json
{
  "id": "s123",
  "name": "Authentication",
  "full_path": "Web App -> Authentication",
  "branch_id": "23a97b231e0dba3c5842d66f8719d48b",
  "parent_id": null,
  "description": "Tests covering login, logout, and password reset.",
  "preconditions": "Staging server is deployed.",
  "level": 1,
  "create_date": "2026-12-18T08:12:03",
  "resource_uri": "/api/v0/suite/s123/"
}
```

The SDK converts them to the models, so the fields are accessed as attributes
of the objects:

```python
test = client.get_by_id(Test, "00007d226b156d682184521a499a2163")
print(test.summary)                       # Verify login with valid credentials
print(test.steps[0].description)          # Enter valid email and password, then click Login.
print(test.labels[0].name)                # smoke
print(test.attachments[0].url)            # https://service2.testuff.com/attachments/screenshot.png
```
