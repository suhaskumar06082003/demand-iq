"""DemandIQ date utility functions."""
from datetime import date, timedelta
import calendar
from typing import Optional


def get_today() -> date:
    """Return today's date."""
    return date.today()


def get_current_month_range(year: int, month: int) -> tuple[date, date]:
    """Return (first_day, last_day) of the given year/month."""
    first_day = date(year, month, 1)
    last_day_num = calendar.monthrange(year, month)[1]
    last_day = date(year, month, last_day_num)
    return first_day, last_day


def get_quarter(d: date) -> int:
    """Return the calendar quarter (1–4) for a given date."""
    return (d.month - 1) // 3 + 1


def get_financial_year(d: date) -> str:
    """Return the Indian financial year string (Apr–Mar), e.g. '2024-25'.

    April 1 of year Y through March 31 of year Y+1 is FY 'Y-(Y+1 last 2 digits)'.
    """
    if d.month >= 4:
        start_year = d.year
    else:
        start_year = d.year - 1
    end_year = (start_year + 1) % 100  # last 2 digits
    return f"{start_year}-{end_year:02d}"


def get_date_range_last_n_days(n: int) -> tuple[date, date]:
    """Return (start_date, end_date) covering the last n days including today."""
    end = get_today()
    start = end - timedelta(days=n - 1)
    return start, end


def is_festival_season(d: date) -> bool:
    """Return True if the date falls within a major Indian festival season.

    Covered periods:
    - Oct–Nov: Navratri / Durga Puja / Dussehra / Diwali / Bhai Dooj
    - Feb–Mar: Holi / Maha Shivratri
    - Apr: Ram Navami / Baisakhi / Eid al-Fitr (approximate)
    - Dec–Jan: Christmas / New Year
    """
    month = d.month
    return month in {10, 11, 2, 3, 4, 12, 1}


def get_season(d: date) -> str:
    """Return the Indian meteorological season for a given date.

    - 'summer'  : March–May
    - 'monsoon' : June–September
    - 'winter'  : November–February
    - 'spring'  : March (overlaps with summer onset — returned as 'spring' for March)

    Note: March is classified as 'spring' (pre-summer transition). April & May are 'summer'.
    """
    month = d.month
    if month == 3:
        return "spring"
    elif month in {4, 5}:
        return "summer"
    elif month in {6, 7, 8, 9}:
        return "monsoon"
    elif month == 10:
        return "summer"   # post-monsoon / retreating, warm — mapped to summer
    else:
        # Nov, Dec, Jan, Feb
        return "winter"


def parse_date_flexible(s: str) -> Optional[date]:
    """Parse a date string in multiple formats.

    Supported formats:
    - YYYY-MM-DD  (ISO)
    - DD/MM/YYYY
    - DD-MM-YYYY

    Returns None if parsing fails.
    """
    if not s:
        return None
    s = s.strip()
    formats = ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%Y"]
    for fmt in formats:
        try:
            return date(*[int(x) for x in __import__("datetime").datetime.strptime(s, fmt).timetuple()[:3]])
        except ValueError:
            continue
    return None


def date_to_week_label(d: date) -> str:
    """Return an ISO week label, e.g. '2024-W12'."""
    iso = d.isocalendar()
    return f"{iso[0]}-W{iso[1]:02d}"


def days_between(d1: date, d2: date) -> int:
    """Return the absolute number of days between two dates."""
    return abs((d2 - d1).days)
