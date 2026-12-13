# python -m tests.evaluation.evaluate_retrieval
import json
from pathlib import Path

from src.retrieval.retriever import retrieve_documents


PROJECT_FOLDER = Path(__file__).resolve().parents[2]

QUESTIONS_PATH = (
    PROJECT_FOLDER / "data" / "evaluation" / "rag_golden_questions.json"
)

# Create reports folder if it doesn't exist
REPORTS_FOLDER = PROJECT_FOLDER / "reports"
REPORTS_FOLDER.mkdir(exist_ok=True)

REPORT_PATH = REPORTS_FOLDER / "retrieval_evaluation.txt"


# Store report lines
report = []


# Print to terminal and save to report
def log(message=""):
    print(message)
    report.append(str(message))


# Load evaluation questions
with open(QUESTIONS_PATH, "r", encoding="utf-8") as file:
    questions = json.load(file)


total_recall = 0
total_reciprocal_rank = 0
evaluated_questions = 0


log("\nRETRIEVAL EVALUATION")
log("-" * 50)


for item in questions:

    question_id = item["id"]
    question = item["question"]
    expected_sources = item["expected_sources"]

    # Skip unanswerable questions
    if item.get("unanswerable", False) or not expected_sources:
        log(f"\n{question_id}: Unanswerable question - Skipped")
        continue

    # Retrieve relevant documents
    retrieved_documents = retrieve_documents(question)

    # Get unique document IDs while preserving retrieval order
    retrieved_sources = []
    seen_sources = set()

    for doc in retrieved_documents:

        document_id = doc.metadata.get("document_id")

        if document_id and document_id not in seen_sources:
            retrieved_sources.append(document_id)
            seen_sources.add(document_id)

    # Calculate Recall@8
    matched_sources = set(expected_sources) & seen_sources

    recall = len(matched_sources) / len(expected_sources)

    # Find rank of first relevant document
    relevant_rank = None

    for rank, source in enumerate(retrieved_sources, start=1):

        if source in expected_sources:
            relevant_rank = rank
            break

    # Calculate Reciprocal Rank
    if relevant_rank is not None:
        reciprocal_rank = 1 / relevant_rank
    else:
        reciprocal_rank = 0

    total_recall += recall
    total_reciprocal_rank += reciprocal_rank
    evaluated_questions += 1

    # Display and store results
    log(f"\nQuestion ID: {question_id}")
    log(f"Retrieved Sources: {retrieved_sources}")
    log(f"Matched Sources: {sorted(matched_sources)}")
    log(f"Recall@8: {recall:.2f}")
    log(f"First Relevant Rank: {relevant_rank}")
    log(f"Reciprocal Rank: {reciprocal_rank:.2f}")


# Calculate final metrics
if evaluated_questions > 0:

    average_recall = total_recall / evaluated_questions
    mrr = total_reciprocal_rank / evaluated_questions

    log("\n" + "=" * 50)
    log("FINAL RETRIEVAL EVALUATION")
    log("=" * 50)

    log(f"Evaluated Questions: {evaluated_questions}")
    log(f"Average Recall@8: {average_recall:.4f}")
    log(f"Average Recall@8 (%): {average_recall * 100:.2f}%")
    log(f"Mean Reciprocal Rank (MRR): {mrr:.4f}")


# Save evaluation report
REPORT_PATH.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print(f"\nReport saved successfully: {REPORT_PATH}")