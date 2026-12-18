"""
Get the list of the tests of a branch.

Usage:
    python samples/list_tests.py BRANCH_ID
"""

import sys

from testuff.client import TestuffClient
from testuff.models import Test

BRANCH_ID = sys.argv[1] if len(sys.argv) > 1 else "b1234567890"

client = TestuffClient(email="USERNAME", password="PASSWORD",
                        base_url="https://service2.testuff.com")

for test in client.get(Test, branch=BRANCH_ID):
    print("{}  {:<10}  {}".format(test.id, test.status or "", test.summary))
