import os
import re
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
from crewai import Agent, Task, Crew, Process, LLM


# STEP 1: Load Gemini API key

load_dotenv()
current_date = datetime.now().strftime("%B %d, %Y")
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env")


# STEP 2: Configure Gemini

llm = LLM(
    model="gemini/gemini-3.1-flash-lite",
    api_key=api_key
)


# STEP 3: Original software requirement

requirement = """
An e-commerce application should allow registered users
to add products to their shopping cart, update product
quantities and proceed to checkout.

Users should not be allowed to checkout if their cart is empty.
"""


# STEP 4: Create Requirement Analyst Agent

requirement_analyst = Agent(
    role="QA Requirement Analyst",

    goal="Analyze software requirements and identify testable functionality.",

    backstory=(
        "You are an experienced QA Engineer who analyzes "
        "software requirements and identifies test scenarios."
    ),

    llm=llm,
    verbose=True,
    allow_delegation=False
)


# STEP 5: Create Test Case Generator Agent

test_generator = Agent(
    role="QA Test Case Generator",

    goal="Generate clear and comprehensive software test cases.",

    backstory=(
        "You are a QA Engineer specializing in positive, "
        "negative, functional and boundary testing."
    ),

    llm=llm,
    verbose=True,
    allow_delegation=False
)


# STEP 6: Create Test Reviewer Agent

test_reviewer = Agent(
    role="Senior QA Test Reviewer",

    goal="Review generated test cases and identify quality issues.",

    backstory=(
        "You are a Senior QA Engineer experienced in "
        "test-case reviews, requirement coverage and "
        "identifying missing scenarios."
    ),

    llm=llm,
    verbose=True,
    allow_delegation=False
)


# STEP 7: Requirement Analysis Task

analysis_task = Task(
    description=f"""
Analyze the following software requirement:

{requirement}

Identify:
1. Main functionalities
2. Positive scenarios
3. Negative scenarios
4. Boundary scenarios
5. Any missing or unclear requirements

Do not invent business rules.
""",

    expected_output="Structured requirement analysis.",

    agent=requirement_analyst,

    output_file="requirement_analysis.txt"
)


# STEP 8: Test Case Generation Task

generation_task = Task(
    description=f"""
Generate software test cases for the requirement:

{requirement}

Use the requirement analysis from the previous task.

Generate test cases with:

1. Test Case ID
2. Test Scenario
3. Preconditions
4. Test Steps
5. Test Data
6. Expected Result
7. Test Type

Include positive, negative, functional and boundary scenarios.

Do not invent unsupported business rules.
Flag undefined behavior for Product Owner clarification.
""",

    expected_output="Detailed software test cases.",

    agent=test_generator,

    context=[analysis_task],

    output_file="generated_test_cases.txt"
)

# STEP 9: Test Review Task

review_task = Task(
    description=f"""
Review the generated test cases against this requirement:

{requirement}

Use the generated test cases from the previous task.

IMPORTANT DATE INSTRUCTIONS:

The current report date is: {current_date}

Use exactly this date in the report.
Do not generate or assume another date.

Review the test cases for:

1. Requirement Coverage
2. Duplicate Test Cases
3. Missing Test Scenarios
4. Positive and Negative Testing
5. Boundary Testing
6. Expected Result Quality
7. Unsupported Assumptions

IMPORTANT:
- Do not invent business requirements.
- Identify ambiguous expected results.
- Flag undefined behavior for Product Owner clarification.
- Mention exact test case IDs when identifying issues.

Generate a QA review report containing:

1. Overall Review Summary
2. Requirement Coverage Analysis
3. Duplicate Test Cases
4. Missing Test Scenarios
5. Unsupported Assumptions
6. Expected Result Review
7. Improvement Recommendations
8. Final Review Status

Do not include a report header.
Do not generate a date or metadata.
Generate only the eight review sections.
""",

    expected_output=(
        "Professional QA Test Review Report containing "
        "eight review sections without a report header."
    ),

    agent=test_reviewer,
    context=[generation_task]
)


# STEP 10: Create Crew

qa_crew = Crew(
    agents=[
        requirement_analyst,
        test_generator,
        test_reviewer
    ],

    tasks=[
        analysis_task,
        generation_task,
        review_task
    ],

    process=Process.sequential,
    verbose=True
)


# STEP 11: Execute workflow

if __name__ == "__main__":

    print("\nStarting CrewAI QA Workflow...\n")

    try:
        result = qa_crew.kickoff()

        review_body = str(result).strip()

        if not review_body:
            raise ValueError(
                "Test Reviewer returned an empty report."
            )

        # Remove any date line generated by Gemini
        review_body = re.sub(
            r"(?im)^\s*(?:\*\*)?Date(?:\*\*)?\s*:\s*.*$",
            "",
            review_body
        ).strip()

        # Create report header using Python
        report_header = f"""# QA TEST REVIEW REPORT

**To:** QA Engineering Team / Test Lead
**From:** Senior QA Test Reviewer
**Date:** {current_date}
**Subject:** E-Commerce Shopping Cart and Checkout Test Review

---

"""

        final_report = report_header + review_body

        # Save final report
        project_folder = Path(__file__).resolve().parent
        report_file = project_folder / "qa_review_report.txt"

        report_file.write_text(
            final_report,
            encoding="utf-8"
        )

        print("\nQA Workflow Completed Successfully!")

        print("\nFinal Review Report:\n")
        print(final_report)

        print("\nGenerated files:")
        print("1. requirement_analysis.txt")
        print("2. generated_test_cases.txt")
        print("3. qa_review_report.txt")

        print(f"\nReport Date: {current_date}")

    except Exception as error:
        print("\nQA Workflow Failed.")
        print(f"Error: {error}")
