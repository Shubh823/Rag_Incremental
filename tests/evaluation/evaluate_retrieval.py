
import json
from pathlib import Path

from src.retrieval.retriever import retrieve_documents


PROJECT_FOLDER = Path(__file__).resolve().parents[2]
QUESTIONS_PATH = PROJECT_FOLDER / "data" / "evaluation" / "rag_golden_questions.json"


with open(QUESTIONS_PATH, "r", encoding="utf-8") as file:
    questions = json.load(file)


total_recall = 0
evaluated_questions = 0

print("\nRETRIEVAL EVALUATION")
print("-" * 50)

for item in questions:

    question_id = item["id"]
    question = item["question"]
    expected_sources = item["expected_sources"]

    # Skip unanswerable questions for source recall
    if item.get("unanswerable", False) or not expected_sources:
        print(f"\n{question_id}: Unanswerable question - Skipped")
        continue

    # Retrieve documents using dense retrieval
    retrieved_documents = retrieve_documents(question)

    # Get unique document IDs from retrieved results
    retrieved_sources = set()

    for doc in retrieved_documents:
        document_id = doc.metadata.get("document_id")
        if document_id:
            retrieved_sources.add(document_id)

    # Find how many expected sources were retrieved
    matched_sources = set(expected_sources) & retrieved_sources

    recall = len(matched_sources) / len(expected_sources)

    total_recall += recall
    evaluated_questions += 1

    print(f"\nQuestion ID: {question_id}")
    print(f"Expected Sources: {expected_sources}")
    print(f"Retrieved Sources: {sorted(retrieved_sources)}")
    print(f"Matched Sources: {sorted(matched_sources)}")
    print(f"Recall@8: {recall:.2f}")


# Calculate average recall
if evaluated_questions > 0:
    average_recall = total_recall / evaluated_questions

    print("\n" + "=" * 50)
    print("FINAL RETRIEVAL EVALUATION")
    print("=" * 50)
    print(f"Evaluated Questions: {evaluated_questions}")
    print(f"Average Recall@8: {average_recall:.2f}")
    print(f"Average Recall@8 (%): {average_recall * 100:.2f}%")
