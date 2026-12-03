from pathlib import Path
from datetime import datetime
import xml.etree.ElementTree as ET

# Locate project folder
project_folder = Path(__file__).resolve().parent

xml_file = project_folder / "test_execution_report.xml"
report_file = project_folder / "test_execution_report.txt"

# Check XML file
if not xml_file.exists():
    raise FileNotFoundError(
        "test_execution_report.xml not found."
    )

# Read XML
tree = ET.parse(xml_file)
root = tree.getroot()

# Collect test cases
test_cases = root.findall(".//testcase")

passed = 0
failed = 0
skipped = 0

results = []

for test in test_cases:

    name = test.get("name", "Unknown Test")

    if test.find("failure") is not None or test.find("error") is not None:
        status = "FAILED"
        failed += 1

    elif test.find("skipped") is not None:
        status = "SKIPPED"
        skipped += 1

    else:
        status = "PASSED"
        passed += 1

    results.append(f"{name}: {status}")

# Generate report
report = f"""
AI QA CREWAI - TEST EXECUTION REPORT
==========================================

Report Generated: {datetime.now().strftime("%B %d, %Y %I:%M %p")}

Project: AI_QA_CrewAI

STLC Stage: Test Execution

Application Under Test:
Sample Python Shopping Cart Application

Testing Framework:
pytest

TEST EXECUTION SUMMARY
------------------------------------------

Total Test Cases: {len(test_cases)}
Passed: {passed}
Failed: {failed}
Skipped: {skipped}

TEST CASE RESULTS
------------------------------------------

{chr(10).join(results)}

==========================================
"""

# Save report
report_file.write_text(report, encoding="utf-8")

print("Test execution report generated successfully!")
print(f"File: {report_file}")
