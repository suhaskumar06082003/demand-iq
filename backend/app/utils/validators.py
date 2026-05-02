"""DemandIQ input validation utilities."""
import re
from datetime import date
from typing import Optional

# ---------------------------------------------------------------------------
# Indian state / UT codes (ISO 3166-2:IN)
# 28 states + 8 Union Territories
# ---------------------------------------------------------------------------
VALID_STATE_CODES: set[str] = {
    # States
    "IN-AP",  # Andhra Pradesh
    "IN-AR",  # Arunachal Pradesh
    "IN-AS",  # Assam
    "IN-BR",  # Bihar
    "IN-CG",  # Chhattisgarh
    "IN-GA",  # Goa
    "IN-GJ",  # Gujarat
    "IN-HR",  # Haryana
    "IN-HP",  # Himachal Pradesh
    "IN-JH",  # Jharkhand
    "IN-KA",  # Karnataka
    "IN-KL",  # Kerala
    "IN-MP",  # Madhya Pradesh
    "IN-MH",  # Maharashtra
    "IN-MN",  # Manipur
    "IN-ML",  # Meghalaya
    "IN-MZ",  # Mizoram
    "IN-NL",  # Nagaland
    "IN-OD",  # Odisha
    "IN-PB",  # Punjab
    "IN-RJ",  # Rajasthan
    "IN-SK",  # Sikkim
    "IN-TN",  # Tamil Nadu
    "IN-TS",  # Telangana
    "IN-TR",  # Tripura
    "IN-UK",  # Uttarakhand
    "IN-UP",  # Uttar Pradesh
    "IN-WB",  # West Bengal
    # Union Territories
    "IN-AN",  # Andaman & Nicobar Islands
    "IN-CH",  # Chandigarh
    "IN-DN",  # Dadra and Nagar Haveli and Daman and Diu (formerly IN-DN / IN-DD merged)
    "IN-DD",  # Daman and Diu (legacy code retained for compatibility)
    "IN-DL",  # Delhi (NCT)
    "IN-JK",  # Jammu & Kashmir
    "IN-LA",  # Ladakh
    "IN-LD",  # Lakshadweep
    "IN-PY",  # Puducherry
}

# Pre-compiled regex patterns
_PINCODE_RE = re.compile(r"^\d{6}$")
_PHONE_RE = re.compile(r"^(?:\+91[\s\-]?)?[6-9]\d{9}$")
_STATE_CODE_RE = re.compile(r"^IN-[A-Z]{2,3}$")


def validate_pincode(pincode: str) -> bool:
    """Validate an Indian postal code.

    Rules:
    - Exactly 6 digits.
    - Must not be all zeros.
    - First digit must be 1–9 (Indian pincodes never start with 0).
    """
    if not pincode or not _PINCODE_RE.match(pincode):
        return False
    if pincode == "000000":
        return False
    if pincode[0] == "0":
        return False
    return True


def validate_phone(phone: str) -> bool:
    """Validate an Indian mobile phone number.

    Accepts:
    - 10-digit numbers starting with 6–9 (e.g. '9876543210')
    - Numbers with +91 prefix (e.g. '+919876543210', '+91 9876543210')
    - Numbers with 91 prefix (e.g. '919876543210')
    """
    if not phone:
        return False
    phone = phone.strip().replace(" ", "").replace("-", "")
    # Strip +91 or 91 prefix
    if phone.startswith("+91"):
        phone = phone[3:]
    elif phone.startswith("91") and len(phone) == 12:
        phone = phone[2:]
    # Now must be 10 digits starting with 6-9
    if re.match(r"^[6-9]\d{9}$", phone):
        return True
    return False


def validate_state_code(code: str) -> bool:
    """Validate an Indian state/UT code against known ISO 3166-2:IN codes."""
    if not code:
        return False
    code = code.strip().upper()
    return code in VALID_STATE_CODES


def sanitize_string(s: str, max_length: int = 255) -> str:
    """Strip leading/trailing whitespace and truncate to max_length characters.

    Also collapses internal runs of whitespace to a single space.
    """
    if not s:
        return ""
    cleaned = " ".join(s.split())  # collapse internal whitespace
    return cleaned[:max_length]


def validate_date_range(start: date, end: date, max_days: int = 366) -> bool:
    """Validate that start <= end and the range does not exceed max_days.

    Returns True if the range is valid, False otherwise.
    """
    if start > end:
        return False
    delta = (end - start).days
    if delta > max_days:
        return False
    return True
