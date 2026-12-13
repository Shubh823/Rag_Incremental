# python -m tests.evaluation.evaluate_answers
import json
from pathlib import Path

from src.retrieval.retriever import retrieve_documents
from src.rag.answer_generator import generate_answer


PROJECT_FOLDER = Path(__file__).resolve().parents[2]

QUESTIONS_PATH = (
    PROJECT_FOLDER / "data" / "evaluation" / "rag_golden_questions.json"
)

# Create reports folder if it doesn't exist
REPORTS_FOLDER = PROJECT_FOLDER / "reports"
REPORTS_FOLDER.mkdir(exist_ok=True)

REPORT_PATH = REPORTS_FOLDER / "answer_evaluation.txt"


# Store report lines
report = []


# Print to terminal and save to report
def log(message=""):
    print(message)
    report.append(str(message))


# Load evaluation questions
with open(QUESTIONS_PATH, "r", encoding="utf-8") as file:
    questions = json.load(file)


log("\nANSWER EVALUATION")
log("-" * 60)


for item in questions:

    # Evaluate only answerable questions
    if item.get("unanswerable", False) or not item["expected_sources"]:
        continue

    question_id = item["id"]
    question = item["question"]
    expected_facts = item["answer_facts"]

    # Retrieve relevant documents
    documents = retrieve_documents(question)

    # Generate answer using retrieved context
    answer = generate_answer(question, documents)

    # Display and store results
    log(f"\nQuestion ID: {question_id}")
    log(f"Question: {question}")

    log("\nExpected Answer Facts:")

    for fact in expected_facts:
        log(f"- {fact}")

    log("\nGenerated Answer:")
    log(answer)

    log("\n" + "-" * 60)


log("\nAnswer generation evaluation completed!")


# Save evaluation report
REPORT_PATH.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print(f"\nReport saved successfully: {REPORT_PATH}")