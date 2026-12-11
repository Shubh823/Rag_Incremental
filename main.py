# Script for ingetion in croma db
# from src.ingestion.ingest import run_ingestion

# run_ingestion()




# Test rag conversestional functionality
# from src.rag.chain import ask_question

# # First question
# result1 = ask_question(
#     "Does my policy cover accidental damage?",
#     "test_chain"
# )

# print("\nFirst Question:")
# print(result1)

# # Follow-up question
# result2 = ask_question(
#     "What about theft?",
#     "test_chain"
# )

# print("\nFollow-up Question:")
# print(result2)




# Test langchain agent which is using 4 tools
# from src.agents.gemini_tool_agent import ask_agent

# session_id = "conversation_test"

# print(ask_agent("My claim ID is CLM-1001", session_id))

# print(ask_agent("Can you check its details?", session_id))





# from src.workflows.graph import graph

# # Test 1: Existing claim
# result = graph.invoke(
#     {"claim_id": "CLM-1004"},
#     config={"recursion_limit": 15}
# )

# print("\nExisting Claim:")
# print("Status:", result["status"])
# print("Report:", result.get("preliminary_report"))


# # Test 2: Unknown claim
# result = graph.invoke(
#     {"claim_id": "CLM-9999"},
#     config={"recursion_limit": 15}
# )

# print("\nUnknown Claim:")
# print("Status:", result["status"])
# print("Errors:", result.get("errors"))



# 




# import time
# from src.workflows.graph import graph


# config = {
#     "configurable": {"thread_id": "trace-test-1"},
#     "recursion_limit": 15
# }

# inputs = {
#     "claim_id": "CLM-1004",
#     "role": "claims_officer"
# }

# start = time.time()

# for event in graph.stream(inputs, config=config):

#     for node_name, output in event.items():

#         print("Node:", node_name)
#         print("Status:", output.get("status"))
#         print("--------------------")

# end = time.time()

# print("Total execution time:", round(end - start, 2), "seconds")



# from src.memory.review_store import (
#     save_review,
#     get_review,
#     get_pending_reviews
# )


# save_review(
#     review_id="REV-TEST-001",
#     claim_id="CLM-1004",
#     thread_id="thread-test-001",
#     recommendation="ready_for_human_review"
# )

# print(get_review("REV-TEST-001"))

# print(get_pending_reviews())

# from src.memory.review_store import delete_test_review

# delete_test_review()

# print("Test review deleted")





from src.memory.chat_store import (
    create_chat,
    get_chats,
    save_chat_message,
    get_chat_messages
)


# Create separate chats
chat1 = create_chat("user_01", "Insurance Questions")

chat2 = create_chat("user_02", "Claim Questions")


# Save messages
save_chat_message(
    "user_01",
    chat1,
    "user",
    "What is comprehensive insurance?"
)

save_chat_message(
    "user_01",
    chat1,
    "assistant",
    "Comprehensive insurance covers eligible damages."
)


# Check user 1
print("User 1 Chats:", get_chats("user_01"))

print("User 1 Messages:", get_chat_messages("user_01", chat1))


# Check user 2
print("User 2 Chats:", get_chats("user_02"))

print("User 2 Messages:", get_chat_messages("user_02", chat2))


# Test isolation
print(
    "User 2 accessing User 1 chat:",
    get_chat_messages("user_02", chat1)
)