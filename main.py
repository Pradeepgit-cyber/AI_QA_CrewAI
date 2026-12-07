# ============================================================
# AI QA CREWAI PROJECT
# Requirement Analysis, Test Generation and Test Review
# ============================================================

import os      #Used to access environment variables.This reads your Gemini API key
import re      #Your project uses it to remove unwanted date lines and duplicate report titles.
import shutil  #Your project copies successfully generated reports from temporary folders into the main project folder.
import tempfile  #Creates temporary folders.These folders allow the AI workflow to generate reports without immediately replacing your existing reports

from pathlib import Path    #Used to manage file and folder locations.
from datetime import datetime #Used to get the current time and date

from dotenv import load_dotenv  #Used to load environment variables from your .env file
from crewai import Agent, Task, Crew, Process, LLM #


# ============================================================
# STEP 1: PROJECT CONFIGURATION
# ============================================================

load_dotenv()    #This loads variables from the .env file.

project_folder = Path(__file__).resolve().parent

api_key = (
    os.getenv("GOOGLE_API_KEY")
    or os.getenv("GEMINI_API_KEY")
)

if not api_key:
    raise ValueError(
        "Gemini API key not found in .env file."
    )


# ============================================================
# STEP 2: GEMINI MODEL CONFIGURATION
# ============================================================

PRIMARY_MODEL = "gemini/gemini-3.1-flash-lite"

BACKUP_MODEL = "gemini/gemini-3.5-flash-lite"


# ============================================================
# STEP 3: GET CURRENT DATE AND TIME
# ============================================================

def get_timestamp():

    return datetime.now().astimezone().strftime(
        "%B %d, %Y, %I:%M:%S %p %Z"
    )


# ============================================================
# STEP 4: DEMO MODE
# ============================================================

def run_demo():

    print("\n====================================")
    print("DEMO MODE - SAVED RESULTS")
    print("====================================")

    print("\nNo Gemini API calls will be made.")
    print("Displaying previously generated results.\n")

    demo_files = [
        ("Original Requirement", "requirement.txt"),
        ("Requirement Analysis", "requirement_analysis.txt"),
        ("Generated Test Cases", "generated_test_cases.txt"),
        ("QA Review Report", "qa_review_report.txt"),
        ("DeepEval Evaluation Report", "qa_evaluation_report.txt"),
        ("Test Execution Report", "test_execution_report.txt")
    ]

    for title, filename in demo_files:

        file_path = project_folder / filename

        print("\n" + "=" * 60)
        print(title)
        print("=" * 60)

        if file_path.exists():

            content = file_path.read_text(
                encoding="utf-8"
            )

            print(content)

        else:

            print(f"File not found: {filename}")

    print("\nDEMO completed successfully.")
    print("Note: These are previously saved results.")


# ============================================================
# STEP 5: CREATE CREWAI AGENTS AND TASKS
# ============================================================

def create_qa_crew(model_name, requirement, output_folder):

    print(f"\nConfiguring CrewAI with: {model_name}")

    llm = LLM(
        model=model_name,
        api_key=api_key
    )

    # --------------------------------------------------------
    # AGENT 1: REQUIREMENT ANALYST
    # --------------------------------------------------------

    requirement_analyst = Agent(

        role="QA Requirement Analyst",

        goal=(
            "Analyze software requirements and identify "
            "testable functionality."
        ),

        backstory=(
            "You are an experienced QA Engineer who analyzes "
            "software requirements and identifies test scenarios."
        ),

        llm=llm,
        verbose=True,
        allow_delegation=False
    )

    # --------------------------------------------------------
    # AGENT 2: TEST CASE GENERATOR
    # --------------------------------------------------------

    test_generator = Agent(

        role="QA Test Case Generator",

        goal=(
            "Generate clear and comprehensive software test cases."
        ),

        backstory=(
            "You are a QA Engineer specializing in positive, "
            "negative, functional and boundary testing."
        ),

        llm=llm,
        verbose=True,
        allow_delegation=False
    )

    # --------------------------------------------------------
    # AGENT 3: TEST REVIEWER
    # --------------------------------------------------------

    test_reviewer = Agent(

        role="Senior QA Test Reviewer",

        goal=(
            "Review generated test cases and identify "
            "quality issues."
        ),

        backstory=(
            "You are a Senior QA Engineer experienced in "
            "requirement coverage, test-case reviews, "
            "expected result validation and identifying "
            "missing scenarios."
        ),

        llm=llm,
        verbose=True,
        allow_delegation=False
    )

    # --------------------------------------------------------
    # TASK 1: REQUIREMENT ANALYSIS
    # --------------------------------------------------------

    analysis_task = Task(

        description=f"""
Analyze the following software requirement:

{requirement}

Identify:

1. Main functionalities
2. Positive scenarios
3. Negative scenarios
4. Boundary scenarios
5. Missing or unclear requirements

IMPORTANT:

- Do not invent business rules.
- Clearly identify undefined behavior.
- Flag unsupported assumptions for clarification.
""",

        expected_output=(
            "Structured software requirement analysis."
        ),

        agent=requirement_analyst,

        output_file=str(
            output_folder / "requirement_analysis.txt"
        )
    )

    # --------------------------------------------------------
    # TASK 2: TEST CASE GENERATION
    # --------------------------------------------------------

    generation_task = Task(

        description=f"""
Generate software test cases for the requirement:

{requirement}

Use the requirement analysis from the previous task.

Generate test cases containing:

1. Test Case ID
2. Test Scenario
3. Preconditions
4. Test Steps
5. Test Data
6. Expected Result
7. Test Type

Include:

- Positive testing
- Negative testing
- Functional testing
- Boundary testing

IMPORTANT:

- Do not invent unsupported business rules.
- Expected results must be clear and testable.
- Avoid ambiguous expected results containing OR.
- Flag undefined behavior for Product Owner clarification.
""",

        expected_output=(
            "Detailed software test cases with clear "
            "expected results."
        ),

        agent=test_generator,

        context=[analysis_task],

        output_file=str(
            output_folder / "generated_test_cases.txt"
        )
    )

    # --------------------------------------------------------
    # TASK 3: TEST CASE REVIEW
    # --------------------------------------------------------

    review_task = Task(

        description=f"""
Review the generated test cases against this requirement:

{requirement}

Use the generated test cases from the previous task.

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
- Do not treat assumptions as confirmed requirements.

Generate a QA review report containing:

1. Overall Review Summary
2. Requirement Coverage Analysis
3. Duplicate Test Cases
4. Missing Test Scenarios
5. Unsupported Assumptions
6. Expected Result Review
7. Improvement Recommendations
8. Final Review Status

Do not generate a report date or metadata.

Generate only the review sections.
""",

        expected_output=(
            "Professional QA Test Review Report "
            "containing eight review sections."
        ),

        agent=test_reviewer,

        context=[generation_task]
    )

    # --------------------------------------------------------
    # CREATE SEQUENTIAL CREW
    # --------------------------------------------------------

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

    return qa_crew


# ============================================================
# STEP 6: CHECK TEMPORARY GEMINI ERRORS
# ============================================================

def is_temporary_error(error):

    error_message = str(error).lower()

    return (
        "503" in error_message
        or "unavailable" in error_message
    )


# ============================================================
# STEP 7: ADD TIMESTAMP TO GENERATED REPORTS
# ============================================================

def add_timestamp_to_report(file_path, timestamp):

    original_content = file_path.read_text(
        encoding="utf-8"
    ).strip()

    if not original_content:
        raise ValueError(
            f"Generated report is empty: {file_path.name}"
        )

    updated_content = (
        f"Generated On: {timestamp}\n"
        f"{'=' * 60}\n\n"
        f"{original_content}\n"
    )

    file_path.write_text(
        updated_content,
        encoding="utf-8"
    )


# ============================================================
# STEP 8: GENERATE QA REVIEW REPORT
# ============================================================

def save_review_report(result, output_folder, timestamp):

    review_body = str(result).strip()

    if not review_body:
        raise ValueError(
            "Test Reviewer returned an empty report."
        )

    # Remove date lines generated by Gemini

    review_body = re.sub(
        r"(?im)^\s*(?:\*\*)?Date(?:\*\*)?\s*:\s*.*$",
        "",
        review_body
    ).strip()

    # Remove an existing exact report title, if present

    review_body = re.sub(
        r"(?im)^\s*#*\s*QA TEST REVIEW REPORT\s*$",
        "",
        review_body
    ).strip()

    # Python creates the official report header

    report_header = f"""# QA TEST REVIEW REPORT

**Generated On:** {timestamp}

**To:** QA Engineering Team / Test Lead
**From:** Senior QA Test Reviewer
**Subject:** Software Requirement Test Case Review

---

"""

    final_report = report_header + review_body

    report_file = output_folder / "qa_review_report.txt"

    report_file.write_text(
        final_report,
        encoding="utf-8"
    )

    return final_report


# ============================================================
# STEP 9: EXECUTE WORKFLOW WITH MODEL FALLBACK
# ============================================================

def execute_workflow(requirement):

    models = [
        PRIMARY_MODEL,
        BACKUP_MODEL
    ]

    # Temporary folders protect previously saved reports.
    # Failed attempts will not overwrite existing reports.

    with tempfile.TemporaryDirectory() as temp_dir:

        temporary_folder = Path(temp_dir)

        for index, model_name in enumerate(models):

            attempt_folder = (
                temporary_folder / f"attempt_{index + 1}"
            )

            attempt_folder.mkdir(
                parents=True,
                exist_ok=True
            )

            print("\n" + "=" * 60)
            print(f"Attempt {index + 1}: {model_name}")
            print("=" * 60)

            try:

                # Create fresh CrewAI agents for this model

                qa_crew = create_qa_crew(
                    model_name,
                    requirement,
                    attempt_folder
                )

                # Execute all three agents

                result = qa_crew.kickoff()

                # Get timestamp after successful execution

                timestamp = get_timestamp()

                # ------------------------------------------------
                # Validate and timestamp requirement analysis
                # ------------------------------------------------

                analysis_file = (
                    attempt_folder / "requirement_analysis.txt"
                )

                if not analysis_file.exists():
                    raise FileNotFoundError(
                        "requirement_analysis.txt was not generated."
                    )

                add_timestamp_to_report(
                    analysis_file,
                    timestamp
                )

                # ------------------------------------------------
                # Validate and timestamp generated test cases
                # ------------------------------------------------

                test_cases_file = (
                    attempt_folder / "generated_test_cases.txt"
                )

                if not test_cases_file.exists():
                    raise FileNotFoundError(
                        "generated_test_cases.txt was not generated."
                    )

                add_timestamp_to_report(
                    test_cases_file,
                    timestamp
                )

                # ------------------------------------------------
                # Generate timestamped QA review report
                # ------------------------------------------------

                final_report = save_review_report(
                    result,
                    attempt_folder,
                    timestamp
                )

                # ------------------------------------------------
                # Save original requirement
                # ------------------------------------------------

                requirement_file = (
                    attempt_folder / "requirement.txt"
                )

                requirement_file.write_text(
                    requirement,
                    encoding="utf-8"
                )

                # ------------------------------------------------
                # Verify all output files
                # ------------------------------------------------

                output_files = [
                    "requirement.txt",
                    "requirement_analysis.txt",
                    "generated_test_cases.txt",
                    "qa_review_report.txt"
                ]

                for filename in output_files:

                    file_path = attempt_folder / filename

                    if not file_path.exists():
                        raise FileNotFoundError(
                            f"Expected output missing: {filename}"
                        )

                    if not file_path.read_text(
                        encoding="utf-8"
                    ).strip():
                        raise ValueError(
                            f"Output file is empty: {filename}"
                        )

                # ------------------------------------------------
                # Copy successful outputs to project folder
                # ------------------------------------------------

                for filename in output_files:

                    shutil.copy2(
                        attempt_folder / filename,
                        project_folder / filename
                    )

                print("\n" + "=" * 60)
                print("QA WORKFLOW COMPLETED SUCCESSFULLY")
                print("=" * 60)

                print(f"\nSuccessful Model: {model_name}")
                print(f"Generated On: {timestamp}")

                print("\nGenerated Files:")
                print("1. requirement.txt")
                print("2. requirement_analysis.txt")
                print("3. generated_test_cases.txt")
                print("4. qa_review_report.txt")

                print("\nFinal QA Review Report:\n")
                print(final_report)

                return True

            except Exception as error:

                print(f"\nWorkflow failed using {model_name}")
                print(f"Error: {error}")

                # Switch to backup model on 503 errors

                if is_temporary_error(error) and index == 0:

                    print("\nPrimary Gemini model unavailable.")
                    print("Switching to backup Gemini model...")

                    continue

                print("\nQA Workflow could not complete.")

                print(
                    "Previously saved reports have not "
                    "been replaced by this failed attempt."
                )

                return False

    return False


# ============================================================
# STEP 10: MAIN PROGRAM
# ============================================================

if __name__ == "__main__":

    print("\n====================================")
    print("AI QA CREWAI PROJECT")
    print("====================================")

    print("\nSelect Execution Mode:")
    print("1. LIVE - Execute CrewAI Agents")
    print("2. DEMO - Display Saved Results")

    mode = input(
        "\nEnter your choice (1 or 2): "
    ).strip()

    if mode == "2":

        run_demo()

    elif mode == "1":

        print("\nLIVE MODE selected.")

        requirement = input(
            "\nEnter your software requirement: "
        ).strip()

        if not requirement:

            print("\nSoftware requirement cannot be empty.")

        else:

            print("\nStarting CrewAI QA Workflow...\n")

            execute_workflow(requirement)

    else:

        print("\nInvalid choice. Please select 1 or 2.")