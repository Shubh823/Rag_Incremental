from src.rag.chain import ask_question

result = ask_question(
    "What is the policyholder's favourite colour?"
)

print("ANSWER:")
print(result["answer"])

print("\nCITATIONS:")
print(result["citations"])