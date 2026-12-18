# Code samples

Samples of the usage of the SDK. All of them use the same credentials:

```python
client = TestuffClient(email="USERNAME", password="PASSWORD",
                        base_url="https://service2.testuff.com")
```

| Sample | Description |
|---|---|
| [list_tests.py](list_tests.py) | Get the list of the tests of a branch |
| [create_test.py](create_test.py) | Create a test in a suite |
| [report_automation.py](report_automation.py) | Report the result of a test that was executed by an automation tool |
| [lab_summary.py](lab_summary.py) | Get the summary of a lab - the statistics of its testers |

More samples are in the [README](../README.md).
