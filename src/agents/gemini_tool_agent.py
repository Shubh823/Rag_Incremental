
from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.tools.claims import get_claim_details
from src.tools.policy import lookup_policy_coverage
from src.tools.estimates import calculate_repair_estimate
from src.tools.knowledge import search_knowledge

from src.memory.conversation import add_message, get_history


# Initialize Gemini
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
)


# Register all available tools
tools = [
    get_claim_details,
    lookup_policy_coverage,
    calculate_repair_estimate,
    search_knowledge
]


# Create the AI agent
agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""
    You are an AI assistant for Northstar Assurance.

    Your responsibilities:
    1. Understand the user's questions and requests.
    2. Use the available tools whenever structured claim,
       policy, repair estimate or document information is required.
    3. Select the appropriate tool and provide its required arguments.
    4. You may use multiple tools when a question requires them.
    5. Use conversation history to understand follow-up questions.
    6. Use retrieved policy documents as the authoritative
       source for policy-related information.
    7. Historical claims are examples only, not policy authority.
    8. Never invent claim or policy information.
    9. Never independently approve, reject or settle a claim.
       Final decisions must be made by an authorized human reviewer.
    10. Explain tool results clearly and naturally.
    """
)



def ask_agent(question, session_id):

    # Get previous conversation messages.
    history = get_history(session_id)

    # Add the latest question to the conversation.
    messages = history + [
        {"role": "user", "content": question}
    ]

    # Invoke the agent with conversation context.
    response = agent.invoke({
        "messages": messages
    })

    # Get the final assistant response.
    answer = response["messages"][-1].content

    # Convert content blocks into a normal string.
    if isinstance(answer, list):
        answer = "\n".join(
            block["text"]
            for block in answer
            if isinstance(block, dict) and "text" in block
        )

    # Save the conversation as text.
    add_message(session_id, "user", question)
    add_message(session_id, "assistant", answer)

    return answer
