
import json
from pathlib import Path

from src.retrieval.retriever import retrieve_documents
from src.rag.answer_generator import generate_answer


PROJECT_FOLDER = Path(__file__).resolve().parents[2]
QUESTIONS_PATH = PROJECT_FOLDER / "data" / "evaluation" / "rag_golden_questions.json"


with open(QUESTIONS_PATH, "r", encoding="utf-8") as file:
    questions = json.load(file)


print("\nANSWER EVALUATION")
print("-" * 60)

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

    print(f"\nQuestion ID: {question_id}")
    print(f"Question: {question}")

    print("\nExpected Answer Facts:")
    for fact in expected_facts:
        print("-", fact)

    print("\nGenerated Answer:")
    print(answer)

    print("\n" + "-" * 60)

print("\nAnswer generation evaluation completed!")
