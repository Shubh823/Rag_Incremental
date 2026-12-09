
import json
from pathlib import Path
from langchain_core.tools import tool


PROJECT_FOLDER = Path(__file__).resolve().parents[2]

RATE_CARD_FILE = PROJECT_FOLDER / "data" / "structured_data" / "rate_card.json"


@tool
def calculate_repair_estimate(
    damage_type: str,
    vehicle_type: str,
    severity: str
) -> str:
    """
    Calculate an indicative repair estimate using the rate card.
    Returns parts cost, labour cost, severity-adjusted cost and tax.
    This is not a final settlement or repair authorisation.
    """

    with open(RATE_CARD_FILE, "r", encoding="utf-8") as file:
        rate_card = json.load(file)

    # Check whether the damage type exists.
    if damage_type not in rate_card["damage_types"]:
        return f"No rate card information found for damage type: {damage_type}"

    # Check whether the vehicle type exists.
    if vehicle_type not in rate_card["labour_rate_per_hour"]:
        return f"No labour rate found for vehicle type: {vehicle_type}"

    # Check whether the severity exists.
    if severity not in rate_card["severity_multiplier"]:
        return f"No severity multiplier found for severity: {severity}"

    damage = rate_card["damage_types"][damage_type]

    # Calculate parts cost.
    parts = damage["parts"]
    parts_cost = sum(parts.values())

    # Calculate labour cost.
    labour_hours = damage["labour_hours"]
    labour_rate = rate_card["labour_rate_per_hour"][vehicle_type]
    labour_cost = labour_hours * labour_rate

    # Apply severity multiplier.
    multiplier = rate_card["severity_multiplier"][severity]

    subtotal = (parts_cost + labour_cost) * multiplier

    # Calculate tax.
    tax = subtotal * rate_card["tax_rate"]

    total_estimate = subtotal + tax

    return json.dumps({
        "rate_card_id": rate_card["rate_card_id"],
        "damage_type": damage_type,
        "vehicle_type": vehicle_type,
        "severity": severity,
        "parts": parts,
        "parts_cost": parts_cost,
        "labour_hours": labour_hours,
        "labour_rate_per_hour": labour_rate,
        "labour_cost": labour_cost,
        "severity_multiplier": multiplier,
        "subtotal": round(subtotal, 2),
        "tax_rate": rate_card["tax_rate"],
        "tax_amount": round(tax, 2),
        "total_estimate": round(total_estimate, 2),
        "currency": rate_card["currency"],
        "calculation_note": rate_card["calculation_note"]
    }, indent=2)
