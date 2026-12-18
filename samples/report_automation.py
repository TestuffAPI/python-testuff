"""
Report the result of a test that was executed by an automation tool.

Usage:
    python samples/report_automation.py BRANCH_ID "Login with valid credentials" passed
"""

import sys

from testuff.client import TestuffClient

BRANCH_ID = sys.argv[1] if len(sys.argv) > 1 else "b1234567890"
NAME = sys.argv[2] if len(sys.argv) > 2 else "Login with valid credentials"
STATUS = sys.argv[3] if len(sys.argv) > 3 else "passed"

client = TestuffClient(email="USERNAME", password="PASSWORD",
                        base_url="https://service2.testuff.com")

token = client.get_token()

run = client.add_automation(
    token,
    branch_id=BRANCH_ID,
    name=NAME,
    status=STATUS,               # passed, blocked or failed
    lab_name="Automation->Selenium",
    seconds=12,
    comment="Passed on Chrome 131 headless",
)

print("The result was reported:", run.id, run.status)
