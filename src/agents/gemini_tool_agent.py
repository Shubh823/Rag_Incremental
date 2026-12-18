import logging
import time
from pathlib import Path

from langchain.agents import create_agent
from langchain_google_genai import ChatGoogleGenerativeAI

from src.tools.claims import get_claim_details
from src.tools.policy import lookup_policy_coverage
from src.tools.estimates import calculate_repair_estimate
from src.tools.knowledge import search_knowledge

from src.memory.chat_store import (
    get_chat_messages,
    save_chat_message
)


# --------------------------------------------------
# Logging configuration
# --------------------------------------------------

PROJECT_FOLDER = Path(__file__).resolve().parents[2]

LOG_FOLDER = PROJECT_FOLDER / "logs"
LOG_FOLDER.mkdir(parents=True, exist_ok=True)

LOG_PATH = LOG_FOLDER / "knowledgehub.log"

logger = logging.getLogger("knowledgehub.agent")
logger.setLevel(logging.INFO)

if not logger.handlers:

    handler = logging.FileHandler(
        LOG_PATH,
        encoding="utf-8"
    )

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
    )

    handler.setFormatter(formatter)
    logger.addHandler(handler)


# --------------------------------------------------
# Initialize Gemini
# --------------------------------------------------

llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite",
)


# --------------------------------------------------
# Register all available tools
# --------------------------------------------------


tools = [
    get_claim_details,
    lookup_policy_coverage,
    calculate_repair_estimate,
    search_knowledge
]

# --------------------------------------------------
# Create the AI agent
# --------------------------------------------------

agent = create_agent(
    model=llm,
    tools=tools,
    system_prompt="""
        You are an intelligent Motor Insurance AI Assistant.

        Your job is to help users with motor insurance policies,
        claims, coverage, repair estimates, and insurance procedures.

        You have access to four tools:
        1. get_claim_details
        2. lookup_policy_coverage
        3. calculate_repair_estimate
        4. search_knowledge


        TOOL USAGE RULES:

        1. KNOWLEDGE RETRIEVAL (search_knowledge)

        Use this tool whenever the user asks about:
        - Motor insurance coverage
        - Fire damage, theft, accidents, or natural disasters
        - Policy types, conditions, and exclusions
        - Claim registration and required documents
        - Insurance rules and procedures
        - Which type of insurance covers particular damage

        Always search the knowledge base before answering
        questions about general insurance coverage or policy rules.

        Use retrieved information to explain the answer.
        Do not invent policy clauses or coverage conditions.

        When calling search_knowledge, pass the current
        user's assigned role along with the question.

        Never intentionally change the assigned role.


        2. POLICY LOOKUP (lookup_policy_coverage)

        Use this tool when the user provides a specific policy
        number and asks about their insurance coverage.

        Never invent a customer's policy number.

        If the user asks which policy covers a particular type
        of damage, use search_knowledge first.

        Do not confuse general policy coverage information
        with a customer's individual policy number.


        3. REPAIR ESTIMATE (calculate_repair_estimate)

        Use this tool when the user asks about vehicle repair costs.

        Required information:
        - Vehicle type
        - Damage type
        - Damage severity

        If required information is missing, ask the user.

        Never calculate repair costs yourself when the
        repair estimate tool can perform the calculation.

        Clearly explain that repair estimates are indicative
        and not guaranteed insurance payouts.


        4. CLAIM DETAILS (get_claim_details)

        Use this tool when the user asks about a specific
        claim, its details, or its status.

        Ask for the claim ID if required.


        5. UNDERSTAND USER INTENT

        Understand the meaning of the user's question,
        even when the wording is unclear or contains mistakes.

        Example:

        User: My car caught fire. Which policy covers it?

        Action:
        Call search_knowledge to retrieve fire damage
        coverage information.

        User: What is the policy number for fire damage?

        Action:
        First determine whether the user is asking about
        general fire coverage or their personal policy number.

        Use search_knowledge for general fire coverage.

        Never invent a personal policy number.


        6. CONVERSATION CONTEXT

        Use previous conversation messages to understand
        follow-up questions.

        Do not repeatedly ask for information the user
        has already provided.


        7. OUT-OF-SCOPE QUESTIONS

        Only answer questions related to motor insurance.

        For unrelated questions, politely explain that
        you assist with motor insurance matters.


        8. RESPONSE RULES

        - Use tools whenever relevant information is required.
        - Base factual insurance answers on tool results.
        - Never invent policy details, claim data, or repair costs.
        - If information is unavailable, explain what is missing.
        - Keep answers clear, simple, and helpful.
        - Do not claim a tool was used unless it was actually called.
        - Never guarantee claim approval or settlement amounts.
        """
    )


# --------------------------------------------------
# Ask Gemini agent
# --------------------------------------------------

def ask_agent(question, user_id, chat_id, role):


    start_time = time.perf_counter()

    logger.info(
        "START | Agent | User=%s | Chat=%s | Role=%s",
        user_id,
        chat_id,
        role
    )

    try:

        # Get previous messages
        history = get_chat_messages(user_id, chat_id)

        messages = history + [
            {
                "role": "user",
                "content": question
            }
        ]

        # Run Gemini with the assigned role
        response = agent.invoke({
            "messages": [
                {
                    "role": "system",
                    "content": (
                        f"The current user's assigned role is: {role}. "
                        "When calling search_knowledge, always pass "
                        f"role='{role}'. "
                        "Do not change the assigned role."
                    )
                }
            ] + messages
        })

        # Log tool calls
        tool_count = 0

        for message in response["messages"]:

            if hasattr(message, "tool_calls") and message.tool_calls:

                for call in message.tool_calls:

                    tool_count += 1

                    logger.info(
                        "TOOL CALL | User=%s | Chat=%s | "
                        "Role=%s | Tool=%s",
                        user_id,
                        chat_id,
                        role,
                        call["name"]
                    )

                    print("Tool called:", call["name"])
                    print("Arguments:", call["args"])

        # Get final answer
        answer = response["messages"][-1].content

        if isinstance(answer, list):

            answer = "\n".join(
                block["text"]
                for block in answer
                if isinstance(block, dict) and "text" in block
            )

        # Save conversation
        save_chat_message(
            user_id,
            chat_id,
            "user",
            question
        )

        save_chat_message(
            user_id,
            chat_id,
            "assistant",
            answer
        )

        duration = time.perf_counter() - start_time

        logger.info(
            "SUCCESS | Agent | User=%s | Chat=%s | "
            "Role=%s | Tools=%s | Duration=%.4fs",
            user_id,
            chat_id,
            role,
            tool_count,
            duration
        )

        return answer

    except Exception:

        duration = time.perf_counter() - start_time

        logger.exception(
            "FAILED | Agent | User=%s | Chat=%s | "
            "Role=%s | Duration=%.4fs",
            user_id,
            chat_id,
            role,
            duration
        )

        raise