# AI QA CrewAI - Test Reviewer Agent

import os
import re
from pathlib import Path
from datetime import datetime

from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM


# ============================================================
# STEP 1: Load API key
# ============================================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env file.")


# ============================================================
# STEP 2: Configure Gemini
# ============================================================

llm = LLM(
    model="gemini/gemini-3.1-flash-lite",
    api_key=api_key
)


# ============================================================
# STEP 3: Get current date
# ============================================================

current_date = datetime.now().strftime("%B %d, %Y")


# ============================================================
# STEP 4: Read existing generated test cases
# ============================================================

project_folder = Path(__file__).resolve().parent

test_cases_file = project_folder / "generated_test_cases.txt"

if not test_cases_file.exists():
    raise FileNotFoundError(
        "generated_test_cases.txt not found."
    )

test_cases = test_cases_file.read_text(
    encoding="utf-8"
).strip()

if not test_cases:
    raise ValueError(
        "Generated test cases file is empty."
    )


# ============================================================
# STEP 5: Original software requirement
# ============================================================

# Read the saved software requirement

requirement_file = project_folder / "requirement.txt"

if not requirement_file.exists():
    raise FileNotFoundError(
        "requirement.txt not found. Run main.py first."
    )

requirement = requirement_file.read_text(
    encoding="utf-8"
).strip()

if not requirement:
    raise ValueError("Software requirement is empty.")


# ============================================================
# STEP 6: Create Test Reviewer Agent
# ============================================================

reviewer = Agent(
    role="Senior QA Test Reviewer",

    goal=(
        "Review generated test cases and identify "
        "quality issues."
    ),

    backstory=(
        "You are an experienced Senior QA Engineer "
        "specializing in requirement coverage, "
        "test-case quality, expected result validation, "
        "and missing scenario analysis."
    ),

    llm=llm,
    verbose=True,
    allow_delegation=False
)


# ============================================================
# STEP 7: Create Review Task
# ============================================================

review_task = Task(

    description=f"""
You are a Senior QA Engineer working as a Test Reviewer Agent.

Generate a professional QA Test Review Report.

IMPORTANT DATE INSTRUCTIONS:

The current report date is: {current_date}

You MUST use exactly this date in the report.

Do not:
- Generate another date
- Assume the date
- Use an old date
- Use a date from your training data

The report must begin with:

QA TEST REVIEW REPORT

To: QA Engineering Team / Test Lead
From: Senior QA Test Reviewer
Date: {current_date}
Subject: E-Commerce Shopping Cart and Checkout Test Review


ORIGINAL REQUIREMENT:
{requirement}


GENERATED TEST CASES:
{test_cases}


Review the test cases for:

1. Requirement Coverage
2. Duplicate Test Cases
3. Missing Test Scenarios
4. Positive and Negative Testing
5. Boundary Testing
6. Expected Result Quality
7. Unsupported Assumptions


IMPORTANT REVIEW RULES:

- Do not invent business requirements.
- Identify ambiguous expected results.
- Flag undefined behavior for Product Owner clarification.
- Mention exact test case IDs when identifying issues.
- Do not treat assumptions as confirmed requirements.
- Ensure expected results are clear and testable.


Generate the QA review report containing:

1. Overall Review Summary

2. Requirement Coverage Analysis

3. Duplicate Test Cases

4. Missing Test Scenarios

5. Unsupported Assumptions

6. Expected Result Review

7. Improvement Recommendations

8. Final Review Status


IMPORTANT:

The report date must be exactly:

{current_date}

Use simple and professional QA terminology.
""",

    expected_output=(
        "Professional QA Test Review Report "
        f"with report date {current_date}."
    ),

    agent=reviewer
)


# ============================================================
# STEP 8: Create reviewer-only Crew
# ============================================================

review_crew = Crew(
    agents=[reviewer],
    tasks=[review_task],
    process=Process.sequential,
    verbose=True
)


# ============================================================
# STEP 9: Execute Test Reviewer
# ============================================================

if __name__ == "__main__":

    print("\nStarting Test Reviewer Agent...")
    print(f"Current Report Date: {current_date}")

    try:

        result = review_crew.kickoff()

        # Convert CrewAI output to text
        review_body = str(result).strip()

        if not review_body:
            raise ValueError(
                "Test Reviewer returned an empty report."
            )

        # ====================================================
        # STEP 10: Ensure correct report date
        # ====================================================

        # Remove any date line generated by Gemini.
        # The official date will be supplied by Python.

        review_body = re.sub(
            r"(?im)^\s*(?:\*\*)?Date(?:\*\*)?\s*:\s*.*$",
            "",
            review_body
        ).strip()

        # Remove an existing report header if Gemini created one.
        # This prevents duplicate titles and metadata.

        review_body = re.sub(
            r"(?im)^\s*#*\s*QA TEST REVIEW REPORT\s*$",
            "",
            review_body
        ).strip()

        # Create the report header directly in Python.

        report_header = f"""# QA TEST REVIEW REPORT

**To:** QA Engineering Team / Test Lead
**From:** Senior QA Test Reviewer
**Date:** {current_date}
**Subject:** E-Commerce Shopping Cart and Checkout Test Review

---

"""

        final_report = report_header + review_body

        # ====================================================
        # STEP 11: Save QA Review Report
        # ====================================================

        report_file = project_folder / "qa_review_report.txt"

        report_file.write_text(
            final_report,
            encoding="utf-8"
        )

        print("\nTest Review Completed Successfully!")

        print("\n" + "=" * 60)
        print("QA TEST REVIEW REPORT")
        print("=" * 60)

        print(final_report)

        print("\nReport saved successfully!")
        print(f"File: {report_file}")
        print(f"Report Date: {current_date}")

    except Exception as error:

        print("\nTest Reviewer Agent failed.")
        print(f"Error: {error}")