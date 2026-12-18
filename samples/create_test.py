"""
Create a test in a suite.

Usage:
    python samples/create_test.py SUITE_ID
"""

import sys

from testuff.client import TestuffClient
from testuff.models import Test

SUITE_ID = sys.argv[1] if len(sys.argv) > 1 else "32772e705dfdfbaec65c70e6afde71cf"

client = TestuffClient(email="USERNAME", password="PASSWORD",
                        base_url="https://service2.testuff.com")

test = client.add(
    Test,
    suite_id=SUITE_ID,
    summary="Verify login with valid credentials",
    preconditions="User account exists and is active.",
    estimated_time="00:01:00",
    priority=2,
    status="approved",
    test_category="Regression",
    labels=["smoke", "regression"],
    steps=[
        {
            "position": 1,
            "description": "Enter valid email and password, then click Login.",
            "expected": "User is redirected to the dashboard.",
        },
    ],
)

print("The test was created:", test.id)
