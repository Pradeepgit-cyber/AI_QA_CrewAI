from pathlib import Path
from html import escape

# Save output in the project folder
PROJECT_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = PROJECT_DIR / "project_architecture.svg"

WIDTH = 1500
HEIGHT = 1050

svg = [
    f'<svg xmlns="http://www.w3.org/2000/svg" '
    f'width="{WIDTH}" height="{HEIGHT}" '
    f'viewBox="0 0 {WIDTH} {HEIGHT}">',

    '<rect width="100%" height="100%" fill="#f5f7fb"/>',

    '<text x="750" y="55" text-anchor="middle" '
    'font-family="Arial" font-size="32" font-weight="bold" '
    'fill="#17365d">AI QA CrewAI - Project Architecture</text>',

    '<defs>',
    '<marker id="arrow" markerWidth="10" markerHeight="10" '
    'refX="9" refY="3" orient="auto">',
    '<path d="M0,0 L0,6 L9,3 z" fill="#52677d"/>',
    '</marker>',
    '</defs>'
]


def rectangle(x, y, w, h, title, subtitle, color):
    svg.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" '
        f'rx="14" fill="{color}" stroke="#45637e" stroke-width="2"/>'
    )

    cx = x + w / 2

    svg.append(
        f'<text x="{cx}" y="{y + 30}" text-anchor="middle" '
        'font-family="Arial" font-size="19" font-weight="bold" '
        f'fill="#17365d">{escape(title)}</text>'
    )

    svg.append(
        f'<text x="{cx}" y="{y + 56}" text-anchor="middle" '
        'font-family="Arial" font-size="15" '
        f'fill="#34495e">{escape(subtitle)}</text>'
    )


def arrow(x1, y1, x2, y2):
    svg.append(
        f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" '
        'stroke="#52677d" stroke-width="2.5" '
        'marker-end="url(#arrow)"/>'
    )


def label(x, text, color):
    svg.append(
        f'<rect x="{x}" y="90" width="440" height="65" '
        f'rx="12" fill="{color}"/>'
    )

    svg.append(
        f'<text x="{x + 220}" y="130" text-anchor="middle" '
        'font-family="Arial" font-size="23" font-weight="bold" '
        f'fill="white">{escape(text)}</text>'
    )


# -------------------------------------------------
# SECTION 1: AI TEST DESIGN
# -------------------------------------------------

label(30, "1. AI Test Design", "#3978b7")

left = [
    ("Business Requirement", "requirement.txt"),
    ("Start AI Workflow", "main.py"),
    ("Agent Coordination", "CrewAI + Gemini LLM"),
    ("Requirement Analyst", "requirement_analysis.txt"),
    ("Test Case Generator", "generated_test_cases.txt"),
    ("Test Case Reviewer", "qa_review_report.txt"),
]

for i, (title, subtitle) in enumerate(left):
    y = 185 + i * 125
    rectangle(30, y, 440, 80, title, subtitle, "#dcecfb")

    if i < len(left) - 1:
        arrow(250, y + 80, 250, y + 120)


# -------------------------------------------------
# SECTION 2: AI OUTPUT EVALUATION
# -------------------------------------------------

label(530, "2. AI Evaluation", "#8262bc")

middle = [
    ("AI Generated Output", "Test cases / agent response"),
    ("DeepEval Framework", "Evaluate AI response quality"),
    ("Evaluation Threshold", "Compare score with threshold"),
    ("Evaluation Report", "qa_evaluation_report.txt"),
]

for i, (title, subtitle) in enumerate(middle):
    y = 185 + i * 170
    rectangle(530, y, 440, 80, title, subtitle, "#eee4fa")

    if i < len(middle) - 1:
        arrow(750, y + 80, 750, y + 165)


# -------------------------------------------------
# SECTION 3: AUTOMATED TEST EXECUTION
# -------------------------------------------------

label(1030, "3. Test Execution", "#329c7a")

right = [
    ("Sample Application", "shopping_cart.py"),
    ("Automated Test Cases", "test_qa_agent.py"),
    ("pytest Execution", "Run executable Python tests"),
    ("Execution Reports", "XML + TXT reports"),
]

for i, (title, subtitle) in enumerate(right):
    y = 185 + i * 170
    rectangle(1030, y, 440, 80, title, subtitle, "#ddf5eb")

    if i < len(right) - 1:
        arrow(1250, y + 80, 1250, y + 165)


# -------------------------------------------------
# CONNECTION: AI OUTPUT TO DEEPEVAL
# -------------------------------------------------

# From generated test cases to evaluation input
svg.append(
    '<path d="M470 715 H495 V225 H530" '
    'fill="none" stroke="#8262bc" stroke-width="3" '
    'marker-end="url(#arrow)"/>'
)


# -------------------------------------------------
# FOOTER
# -------------------------------------------------

svg.append(
    '<text x="750" y="1000" text-anchor="middle" '
    'font-family="Arial" font-size="20" '
    'fill="#34495e">'
    'CrewAI coordinates agents | Gemini powers AI | '
    'DeepEval evaluates AI output | pytest executes tests'
    '</text>'
)

svg.append("</svg>")

OUTPUT_FILE.write_text("\n".join(svg), encoding="utf-8")

print("Flowchart generated successfully!")
print(f"Saved at: {OUTPUT_FILE}")