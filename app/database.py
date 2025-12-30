import json
import os
from typing import Optional, List, Dict
from datetime import datetime


class PharmacyDatabase:
    def __init__(self, data_file: str = "data/pharmacy_data.json"):
        """Loads the database from JSON file"""
        self.data_file = data_file
        self.data = self._load_data()

    def _load_data(self) -> Dict:
        """Loads data from file"""
        file_path = os.path.join(os.path.dirname(__file__), '..', self.data_file)
        with open(file_path, 'r', encoding='utf-8') as f:
            return json.load(f)

    def get_medication_by_name(self, name: str) -> Optional[Dict]:
        """
        Searches for medication by name (Hebrew or English)

        Args:
            name: Medication name

        Returns:
            Medication information or None if not found
        """
        name_lower = name.lower().strip()

        for med in self.data['medications']:
            if (name_lower in med['name_he'].lower() or
                    name_lower in med['name_en'].lower()):
                return med

        return None

    def get_medication_by_id(self, med_id: str) -> Optional[Dict]:
        """
        Searches for medication by ID

        Args:
            med_id: Medication ID

        Returns:
            Medication information or None if not found
        """
        for med in self.data['medications']:
            if med['id'] == med_id:
                return med

        return None

    def check_stock(self, medication_id: str) -> Dict:
        """
        Checks stock availability

        Args:
            medication_id: Medication ID

        Returns:
            Dictionary with stock information
        """
        med = self.get_medication_by_id(medication_id)

        if not med:
            return {
                "available": False,
                "quantity": 0,
                "message": "Medication not found in system"
            }

        available = med['stock_quantity'] > 0

        return {
            "available": available,
            "quantity": med['stock_quantity'],
            "medication_name": med['name_he'],
            "message": f"In stock: {med['stock_quantity']} units" if available else "Out of stock"
        }

    def check_prescription_required(self, medication_id: str) -> Dict:
        """
        Checks if medication requires prescription

        Args:
            medication_id: Medication ID

        Returns:
            Dictionary with prescription requirement information
        """
        med = self.get_medication_by_id(medication_id)

        if not med:
            return {
                "found": False,
                "message": "Medication not found in system"
            }

        return {
            "found": True,
            "medication_name": med['name_he'],
            "requires_prescription": med['requires_prescription'],
            "message": "This medication requires a prescription" if med['requires_prescription'] else "This medication does not require a prescription"
        }

    def search_medications_by_symptom(self, symptom: str) -> List[Dict]:
        """
        Searches for medications by symptom

        Args:
            symptom: Symptom to search for

        Returns:
            List of matching medications
        """
        symptom_lower = symptom.lower().strip()
        matching_meds = []

        for med in self.data['medications']:
            # Check if symptom appears in medication's symptom list
            for med_symptom in med['symptoms']:
                if symptom_lower in med_symptom.lower():
                    matching_meds.append({
                        "id": med['id'],
                        "name_he": med['name_he'],
                        "name_en": med['name_en'],
                        "description_he": med['description_he'],
                        "requires_prescription": med['requires_prescription'],
                        "in_stock": med['stock_quantity'] > 0
                    })
                    break

        return matching_meds

    def get_user_by_phone(self, phone: str) -> Optional[Dict]:
        """
        Searches for user by phone number

        Args:
            phone: Phone number

        Returns:
            User information or None
        """
        phone_cleaned = phone.strip().replace('-', '').replace(' ', '')

        for user in self.data['users']:
            user_phone_cleaned = user['phone'].replace('-', '').replace(' ', '')
            if phone_cleaned == user_phone_cleaned:
                return user

        return None

    def get_user_prescriptions(self, user_id: str) -> Dict:
        """
        Returns all prescriptions for a user

        Args:
            user_id: User ID

        Returns:
            Dictionary with prescription information
        """
        for user in self.data['users']:
            if user['id'] == user_id:
                prescriptions_with_details = []

                for rx in user['prescriptions']:
                    med = self.get_medication_by_id(rx['medication_id'])

                    # Check if prescription is still valid
                    expiry_date = datetime.strptime(rx['expiry_date'], '%Y-%m-%d')
                    is_valid = expiry_date > datetime.now()

                    prescriptions_with_details.append({
                        "prescription_id": rx['prescription_id'],
                        "medication_name": med['name_he'] if med else "Unknown",
                        "medication_id": rx['medication_id'],
                        "issued_date": rx['issued_date'],
                        "expiry_date": rx['expiry_date'],
                        "is_valid": is_valid,
                        "doctor_name": rx['doctor_name'],
                        "refills_remaining": rx['refills_remaining']
                    })

                return {
                    "found": True,
                    "user_name": user['name'],
                    "prescriptions": prescriptions_with_details
                }

        return {
            "found": False,
            "message": "User not found in system"
        }