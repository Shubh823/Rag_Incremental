
import json
from pathlib import Path
from langchain_core.tools import tool


# Get the project root directory
PROJECT_FOLDER = Path(__file__).resolve().parents[2]

# Claims JSON file path
CLAIMS_FILE = PROJECT_FOLDER / "data" / "structured_data" / "claims.json"


@tool
def get_claim_details(claim_id: str) -> str:
    """
    Get claim details using a claim ID.
    Returns claim status, policy number, damage details and evidence information.
    """

    with open(CLAIMS_FILE, "r", encoding="utf-8") as file:
        claims = json.load(file)

    for claim in claims:
        if claim["claim_id"] == claim_id:
            return json.dumps(claim, indent=2)

    return f"No claim found with claim ID: {claim_id}"
