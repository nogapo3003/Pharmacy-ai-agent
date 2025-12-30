from typing import Dict, List
from app.database import PharmacyDatabase

# Create database instance
db = PharmacyDatabase()


def get_medication_by_name(name: str) -> Dict:
    """
    Tool for searching medication by name

    Args:
        name: Medication name in Hebrew or English

    Returns:
        Complete medication information
    """
    medication = db.get_medication_by_name(name)

    if not medication:
        return {
            "success": False,
            "message": f"Medication '{name}' not found"
        }

    return {
        "success": True,
        "medication": {
            "id": medication['id'],
            "name_he": medication['name_he'],
            "name_en": medication['name_en'],
            "active_ingredient": medication['active_ingredient'],
            "dosage": medication['dosage'],
            "description_he": medication['description_he'],
            "usage_instructions_he": medication['usage_instructions_he'],
            "requires_prescription": medication['requires_prescription'],
            "stock_quantity": medication['stock_quantity']
        }
    }


def check_stock(medication_id: str) -> Dict:
    """
    Tool for checking stock availability

    Args:
        medication_id: Medication ID

    Returns:
        Stock availability information
    """
    return db.check_stock(medication_id)


def check_prescription_required(medication_id: str) -> Dict:
    """
    Tool for checking if medication requires prescription

    Args:
        medication_id: Medication ID

    Returns:
        Whether medication requires prescription
    """
    return db.check_prescription_required(medication_id)


def search_medications_by_symptom(symptom: str) -> Dict:
    """
    Tool for searching medications by symptom

    Args:
        symptom: Symptom (headache, fever, etc.)

    Returns:
        List of matching medications
    """
    medications = db.search_medications_by_symptom(symptom)

    if not medications:
        return {
            "success": False,
            "message": f"No medications found for symptom '{symptom}'"
        }

    return {
        "success": True,
        "symptom": symptom,
        "medications": medications
    }


def get_user_prescriptions(phone: str) -> Dict:
    """
    Tool for getting user prescriptions by phone number

    Args:
        phone: User's phone number

    Returns:
        User's prescription list
    """
    user = db.get_user_by_phone(phone)

    if not user:
        return {
            "success": False,
            "message": "User not found in system"
        }

    prescriptions_data = db.get_user_prescriptions(user['id'])

    return {
        "success": True,
        "user_name": prescriptions_data['user_name'],
        "prescriptions": prescriptions_data['prescriptions']
    }


# Tool definitions for OpenAI
# Each tool is defined with name, description, and parameters
TOOLS_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_medication_by_name",
            "description": "Search for medication by name in Hebrew or English. Use this tool when customer asks about a specific medication.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "Medication name in Hebrew or English"
                    }
                },
                "required": ["name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_stock",
            "description": "Check medication availability in stock. Use this tool after finding a medication and need to check if it's in stock.",
            "parameters": {
                "type": "object",
                "properties": {
                    "medication_id": {
                        "type": "string",
                        "description": "Medication ID (e.g., med_001)"
                    }
                },
                "required": ["medication_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_prescription_required",
            "description": "Check if medication requires a prescription. Use this tool when you need to know if customer needs a prescription.",
            "parameters": {
                "type": "object",
                "properties": {
                    "medication_id": {
                        "type": "string",
                        "description": "Medication ID (e.g., med_001)"
                    }
                },
                "required": ["medication_id"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_medications_by_symptom",
            "description": "Search for medications suitable for a symptom. Use this tool when customer describes a symptom and doesn't know which medication they need.",
            "parameters": {
                "type": "object",
                "properties": {
                    "symptom": {
                        "type": "string",
                        "description": "Symptom (e.g., headache, fever, inflammation)"
                    }
                },
                "required": ["symptom"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_user_prescriptions",
            "description": "Get customer's prescription list by phone number. Use this tool when customer wants to know their prescriptions.",
            "parameters": {
                "type": "object",
                "properties": {
                    "phone": {
                        "type": "string",
                        "description": "Customer's phone number"
                    }
                },
                "required": ["phone"]
            }
        }
    }
]

# Dictionary mapping tool names to actual functions
TOOLS_MAP = {
    "get_medication_by_name": get_medication_by_name,
    "check_stock": check_stock,
    "check_prescription_required": check_prescription_required,
    "search_medications_by_symptom": search_medications_by_symptom,
    "get_user_prescriptions": get_user_prescriptions
}