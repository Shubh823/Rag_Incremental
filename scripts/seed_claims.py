# to run the file
# python -m scripts.create_emmbedings

import json
from pathlib import Path

from src.database.database import SessionLocal, Base, engine
from src.database.models import Claim


# Project root
PROJECT_FOLDER = Path(__file__).resolve().parents[1]

CLAIMS_FILE = (
    PROJECT_FOLDER / "data" / "structured_data" / "claims.json"
)


# Create database tables
Base.metadata.create_all(bind=engine)


# Load existing claims
with open(CLAIMS_FILE, "r", encoding="utf-8") as file:
    claims = json.load(file)


db = SessionLocal()

added = 0
skipped = 0

try:

    for claim in claims:

        # Check if claim already exists
        existing = db.get(Claim, claim["claim_id"])

        if existing:
            skipped += 1
            continue

        # Create claim from JSON fields
        new_claim = Claim(**claim)

        db.add(new_claim)
        added += 1

    db.commit()

finally:
    db.close()


print("Claims added:", added)
print("Claims skipped:", skipped)
