from pathlib import Path

from deepeval import assert_test
from deepeval.metrics import GEval
from deepeval.test_case import LLMTestCase, SingleTurnParams


# STEP 1: Original software requirement

# Read the same requirement used by CrewAI

project_folder = Path(__file__).resolve().parent

requirement_file = project_folder / "requirement.txt"

if not requirement_file.exists():
    raise FileNotFoundError(
        "requirement.txt not found."
    )

requirement = requirement_file.read_text(
    encoding="utf-8"
).strip()

if not requirement:
    raise ValueError("Software requirement is empty.")


# STEP 2: Read CrewAI-generated test cases

project_folder = Path(__file__).resolve().parent

test_cases_file = project_folder / "generated_test_cases.txt"

if not test_cases_file.exists():
    raise FileNotFoundError(
        "generated_test_cases.txt not found. "
        "Generate test cases before running DeepEval."
    )

generated_test_cases = test_cases_file.read_text(
    encoding="utf-8"
).strip()

if not generated_test_cases:
    raise ValueError(
        "generated_test_cases.txt is empty."
    )


# STEP 3: Create DeepEval test case

test_case = LLMTestCase(
    input=requirement,
    actual_output=generated_test_cases
)


# STEP 4: Define QA evaluation metric

qa_quality_metric = GEval(
    name="CrewAI QA Test Case Evaluation",

    criteria="""
Evaluate the AI-generated software test cases against
the original software requirement.

Check these three areas:

1. Requirement Relevance
   Are the generated test cases relevant to the requirement?

2. Requirement Coverage
   Do the generated test cases cover:
   - Adding products to the shopping cart
   - Updating product quantities
   - Proceeding to checkout
   - Preventing checkout when the cart is empty

3. Test Case Quality
   Are the test cases clear, executable, and testable?
   Do they contain meaningful steps and expected results?

Penalize unsupported business assumptions and ambiguous
expected results.

Do not require functionality outside the original requirement.
""",

    evaluation_params=[
        SingleTurnParams.INPUT,
        SingleTurnParams.ACTUAL_OUTPUT
    ],

    threshold=0.7
)


# STEP 5: Execute DeepEval

def test_qa_agent():

    assert_test(
        test_case,
        [qa_quality_metric]
    )