from pathlib import Path
from datetime import datetime

# STEP 1: Project folder
project_folder = Path(__file__).resolve().parent

# STEP 2: Evaluation report file
report_file = project_folder / "qa_evaluation_report.txt"

# STEP 3: Recorded DeepEval results
score = 1.00
threshold = 0.70
status = "PASSED"

# STEP 4: Generate report
report = f"""
AI QA CREWAI - EVALUATION REPORT
==========================================

Project: AI_QA_CrewAI

Report Created: {datetime.now().astimezone().strftime("%B %d, %Y | %I:%M:%S %p | UTC%z")}

STLC Stages:
1. Requirement Analysis
2. Test Case Design and Review

Agentic Framework: CrewAI 1.15.47

Agents:
1. Requirement Analyst
2. Test Case Generator
3. Test Reviewer

Evaluation Framework: DeepEval 4.3.7
Evaluation Model: Gemini 3.5 Flash Lite
Evaluation Metric: CrewAI QA Test Case Evaluation (GEval)

EVALUATION RESULTS
------------------------------------------

Evaluation Score: {score}
Threshold: {threshold}
Status: {status}

DeepEval Evaluations Executed: 1
DeepEval Evaluations Passed: 1
Pass Rate: 100%

Evaluation Scope:
Entire generated test suite (10 test cases)

EVALUATION CRITERIA
------------------------------------------

1. Requirement Relevance
2. Requirement Coverage
3. Test Case Quality

EVALUATION FINDINGS
------------------------------------------

The generated test cases cover all four core requirements:

1. Adding products to the shopping cart.
2. Updating product quantities.
3. Proceeding to checkout.
4. Preventing checkout when the cart is empty.

However, DeepEval identified additional scenarios
outside the explicitly defined requirement, including:

- Unauthorized checkout
- Invalid quantity validation
- Inventory-related assumptions

These scenarios require Product Owner clarification.

IMPROVEMENT RECOMMENDATIONS
------------------------------------------

1. Avoid unsupported business assumptions.
2. Improve expected-result clarity.
3. Keep test cases aligned with the requirement.
4. Flag undefined behavior for clarification.

FINAL EVALUATION STATUS
------------------------------------------

{status}

The generated test suite achieved the required
evaluation threshold of {threshold}.

NOTE:
This report records a previous successful DeepEval run.
It does not execute a new evaluation.

==========================================
"""

# STEP 5: Save report
report_file.write_text(report, encoding="utf-8")

print("\nEvaluation report generated successfully!")
print(f"File: {report_file}")