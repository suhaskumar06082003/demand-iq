"""DemandIQ money / currency utility functions."""
from typing import Optional


def format_inr(amount: float) -> str:
    """Format a float as Indian Rupee string using the Indian number system.

    Example: 123456.78 → '₹1,23,456.78'
    """
    # Separate integer and decimal parts
    negative = amount < 0
    amount = abs(amount)
    paise_str = f"{amount:.2f}"
    integer_part, decimal_part = paise_str.split(".")

    # Indian grouping: last 3 digits, then groups of 2
    int_val = int(integer_part)
    if int_val == 0:
        grouped = "0"
    else:
        digits = list(integer_part)
        # rightmost 3 digits form first group
        if len(digits) <= 3:
            grouped = integer_part
        else:
            # first group: last 3
            result_parts = ["".join(digits[-3:])]
            remaining = digits[:-3]
            # subsequent groups of 2 from right
            while remaining:
                result_parts.append("".join(remaining[-2:]))
                remaining = remaining[:-2]
            grouped = ",".join(reversed(result_parts))

    sign = "-" if negative else ""
    return f"{sign}₹{grouped}.{decimal_part}"


def crore_to_float(crores: float) -> float:
    """Convert crore value to float (1 crore = 10,000,000)."""
    return crores * 1_00_00_000  # 1e7


def lakh_to_float(lakhs: float) -> float:
    """Convert lakh value to float (1 lakh = 100,000)."""
    return lakhs * 1_00_000  # 1e5


def float_to_crore_label(amount: float) -> str:
    """Format a float amount as a human-readable Indian scale label.

    - >= 1 Cr  → '1.2 Cr'
    - >= 1 L   → '45.3 L'
    - >= 1 K   → '12.5 K'
    - else     → '999'
    """
    if amount < 0:
        sign = "-"
        amount = abs(amount)
    else:
        sign = ""

    crore = 1_00_00_000
    lakh = 1_00_000
    thousand = 1_000

    if amount >= crore:
        return f"{sign}{amount / crore:.1f} Cr"
    elif amount >= lakh:
        return f"{sign}{amount / lakh:.1f} L"
    elif amount >= thousand:
        return f"{sign}{amount / thousand:.1f} K"
    else:
        return f"{sign}{int(amount)}"


def calculate_pct_change(old: float, new: float) -> Optional[float]:
    """Calculate percentage change from old to new.

    Returns None if old is 0 (to avoid division by zero).
    """
    if old == 0:
        return None
    return ((new - old) / abs(old)) * 100.0


def calculate_market_share(brand_sales: float, total_market: float) -> float:
    """Calculate market share percentage (0–100).

    Returns 0.0 if total_market is 0.
    """
    if total_market <= 0:
        return 0.0
    share = (brand_sales / total_market) * 100.0
    # Clamp to [0, 100]
    return max(0.0, min(100.0, share))
