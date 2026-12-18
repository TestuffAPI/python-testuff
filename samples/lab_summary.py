"""
Get the summary of a lab - the statistics of its testers.

Usage:
    python samples/lab_summary.py LAB_ID
"""

import sys

from testuff.client import TestuffClient

LAB_ID = sys.argv[1] if len(sys.argv) > 1 else "lab9988"

client = TestuffClient(email="USERNAME", password="PASSWORD",
                        base_url="https://service2.testuff.com")

summary = client.get_lab_summary(LAB_ID)

print("{}  {}".format(summary.name, summary.product_version))
for tester in summary.testers or []:
    print("  {:<20} passed: {:<4} failed: {:<4} blocked: {:<4} not run: {:<4}".format(
        tester.name, tester.passed, tester.failed, tester.blocked, tester.not_run))
