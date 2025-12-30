from typing import Dict, List
from app.database import PharmacyDatabase

# יצירת instance של מסד הנתונים
db = PharmacyDatabase()


def get_medication_by_name(name: str) -> Dict:
    """
    כלי לחיפוש תרופה לפי שם

    Args:
        name: שם התרופה בעברית או אנגלית

    Returns:
        מידע מלא על התרופה
    """
    medication = db.get_medication_by_name(name)

    if not medication:
        return {
            "success": False,
            "message": f"לא נמצאה תרופה בשם '{name}'"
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
    כלי לבדיקת זמינות במלאי

    Args:
        medication_id: מזהה התרופה

    Returns:
        מידע על זמינות במלאי
    """
    return db.check_stock(medication_id)


def check_prescription_required(medication_id: str) -> Dict:
    """
    כלי לבדיקה אם תרופה דורשת מרשם

    Args:
        medication_id: מזהה התרופה

    Returns:
        האם התרופה דורשת מרשם
    """
    return db.check_prescription_required(medication_id)


def search_medications_by_symptom(symptom: str) -> Dict:
    """
    כלי לחיפוש תרופות לפי תסמין

    Args:
        symptom: התסמין (כאב ראש, חום וכו')

    Returns:
        רשימת תרופות מתאימות
    """
    medications = db.search_medications_by_symptom(symptom)

    if not medications:
        return {
            "success": False,
            "message": f"לא נמצאו תרופות לתסמין '{symptom}'"
        }

    return {
        "success": True,
        "symptom": symptom,
        "medications": medications
    }


def get_user_prescriptions(phone: str) -> Dict:
    """
    כלי לקבלת מרשמים של משתמש לפי מספר טלפון

    Args:
        phone: מספר טלפון של המשתמש

    Returns:
        רשימת מרשמים של המשתמש
    """
    user = db.get_user_by_phone(phone)

    if not user:
        return {
            "success": False,
            "message": "משתמש לא נמצא במערכת"
        }

    prescriptions_data = db.get_user_prescriptions(user['id'])

    return {
        "success": True,
        "user_name": prescriptions_data['user_name'],
        "prescriptions": prescriptions_data['prescriptions']
    }


# הגדרת הכלים עבור OpenAI
# כל כלי מוגדר עם שם, תיאור, ופרמטרים
TOOLS_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "get_medication_by_name",
            "description": "חיפוש תרופה לפי שם בעברית או אנגלית. השתמש בכלי הזה כאשר הלקוח שואל על תרופה ספציפית.",
            "parameters": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": "string",
                        "description": "שם התרופה בעברית או אנגלית"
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
            "description": "בדיקת זמינות תרופה במלאי. השתמש בכלי הזה אחרי שמצאת תרופה וצריך לבדוק אם יש אותה במלאי.",
            "parameters": {
                "type": "object",
                "properties": {
                    "medication_id": {
                        "type": "string",
                        "description": "מזהה התרופה (למשל: med_001)"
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
            "description": "בדיקה האם תרופה דורשת מרשם רופא. השתמש בכלי הזה כשצריך לדעת אם הלקוח צריך מרשם.",
            "parameters": {
                "type": "object",
                "properties": {
                    "medication_id": {
                        "type": "string",
                        "description": "מזהה התרופה (למשל: med_001)"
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
            "description": "חיפוש תרופות מתאימות לתסמין. השתמש בכלי הזה כשהלקוח מתאר תסמין ולא יודע איזו תרופה הוא צריך.",
            "parameters": {
                "type": "object",
                "properties": {
                    "symptom": {
                        "type": "string",
                        "description": "התסמין (למשל: כאב ראש, חום, דלקת)"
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
            "description": "קבלת רשימת מרשמים של לקוח לפי מספר טלפון. השתמש בכלי הזה כשלקוח רוצה לדעת מה המרשמים שלו.",
            "parameters": {
                "type": "object",
                "properties": {
                    "phone": {
                        "type": "string",
                        "description": "מספר טלפון של הלקוח"
                    }
                },
                "required": ["phone"]
            }
        }
    }
]

# מילון שמקשר בין שמות הכלים לפונקציות בפועל
TOOLS_MAP = {
    "get_medication_by_name": get_medication_by_name,
    "check_stock": check_stock,
    "check_prescription_required": check_prescription_required,
    "search_medications_by_symptom": search_medications_by_symptom,
    "get_user_prescriptions": get_user_prescriptions
}