"""Generate `mysql/seeds/003_census_geo.sql` from the Census 2011 source data.

Reads:
  - 2011-IndiaState-0000.xlsx     -> India + state totals (used to OVERWRITE
                                      population on existing state rows)
  - consolidated_pincode_census.csv -> 568 districts, 17,239 pincodes,
                                      1,458 important towns

Strategy (locked with the user):
  - States: UPDATE existing geo_regions rows by name to use Census 2011 totals.
  - Districts: INSERT IGNORE rows with code IN-DST-<state>-<dcode>; parent_id
    is the seeded state's gr-XX id, looked up by 2011 state code.
  - Pincodes: INSERT IGNORE 17,239 rows with code IN-PIN-<6digit>; parent is
    the district inserted above. Population copied from district (CSV limit).
  - Important towns: INSERT IGNORE 1,458 rows at level=taluk (DemandIQ enum
    has no 'town' level); code IN-TWN-<state>-<dcode>-<rank>.

Run from the repo root:
    python backend/scripts/generate_census_seed.py
Output:
    mysql/seeds/003_census_geo.sql
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]   # repo root
XLSX = ROOT / "data" / "2011-IndiaState-0000.xlsx"
CSV  = ROOT / "data" / "consolidated_pincode_census.csv"
OUT  = ROOT / "mysql" / "seeds" / "003_census_geo.sql"

# Allow source paths to be overridden via CLI for our smoke-test run from
# outside the repo (the data lives in another mounted folder during dev).
if len(sys.argv) >= 3:
    XLSX = Path(sys.argv[1])
    CSV  = Path(sys.argv[2])
if len(sys.argv) >= 4:
    OUT = Path(sys.argv[3])

# 2011 Census state code -> seeded gr-XX id (from mysql/seeds/001_geo_regions.sql)
# Telangana (created 2014) didn't exist in 2011; its 2011 districts are under AP (28).
STATE_CODE_TO_ID: dict[int, str] = {
    1: "gr-jk", 2: "gr-hp", 3: "gr-pb", 4: "gr-ch-ut", 5: "gr-uk",
    6: "gr-hr", 7: "gr-dl", 8: "gr-rj", 9: "gr-up", 10: "gr-bi",
    11: "gr-sk", 12: "gr-ar", 13: "gr-nag", 14: "gr-mn", 15: "gr-mi",
    16: "gr-tr", 17: "gr-mg", 18: "gr-as", 19: "gr-wb", 20: "gr-jh",
    21: "gr-od", 22: "gr-ch", 23: "gr-mp", 24: "gr-gj", 25: "gr-dn",
    26: "gr-dn", 27: "gr-mh", 28: "gr-ap", 29: "gr-ka", 30: "gr-ga",
    31: "gr-lk", 32: "gr-kl", 33: "gr-tn", 34: "gr-py", 35: "gr-an",
}

# State name (UPPERCASE from xlsx) -> name as it appears in seed for UPDATE WHERE
XLSX_NAME_TO_SEED_NAME: dict[str, str] = {
    "JAMMU & KASHMIR": "Jammu & Kashmir",
    "HIMACHAL PRADESH": "Himachal Pradesh",
    "PUNJAB": "Punjab",
    "CHANDIGARH": "Chandigarh",
    "UTTARAKHAND": "Uttarakhand",
    "HARYANA": "Haryana",
    "NCT OF DELHI": "Delhi",
    "RAJASTHAN": "Rajasthan",
    "UTTAR PRADESH": "Uttar Pradesh",
    "BIHAR": "Bihar",
    "SIKKIM": "Sikkim",
    "ARUNACHAL PRADESH": "Arunachal Pradesh",
    "NAGALAND": "Nagaland",
    "MANIPUR": "Manipur",
    "MIZORAM": "Mizoram",
    "TRIPURA": "Tripura",
    "MEGHALAYA": "Meghalaya",
    "ASSAM": "Assam",
    "WEST BENGAL": "West Bengal",
    "JHARKHAND": "Jharkhand",
    "ODISHA": "Odisha",
    "CHHATTISGARH": "Chhattisgarh",
    "MADHYA PRADESH": "Madhya Pradesh",
    "GUJARAT": "Gujarat",
    "DAMAN & DIU": "Dadra & Nagar Haveli and Daman & Diu",
    "DADRA & NAGAR HAVELI": "Dadra & Nagar Haveli and Daman & Diu",
    "MAHARASHTRA": "Maharashtra",
    "ANDHRA PRADESH": "Andhra Pradesh",
    "KARNATAKA": "Karnataka",
    "GOA": "Goa",
    "LAKSHADWEEP": "Lakshadweep",
    "KERALA": "Kerala",
    "TAMIL NADU": "Tamil Nadu",
    "PUDUCHERRY": "Puducherry",
    "ANDAMAN & NICOBAR ISLANDS": "Andaman & Nicobar",
}

DIST_RX = re.compile(
    r"^District\s+(?P<dname>.+?)\s*\((?P<dcode>\d+)\)\s*,\s*(?P<sname>.+?)\s*\((?P<scode>\d+)\)\s*$"
)


def sql_str(v) -> str:
    """SQL-escape a value as a quoted string, or return NULL."""
    if v is None or (isinstance(v, float) and pd.isna(v)):
        return "NULL"
    s = str(v).replace("\\", "\\\\").replace("'", "''")
    return f"'{s}'"


def sql_int(v) -> str:
    if v is None or pd.isna(v):
        return "NULL"
    try:
        return str(int(float(str(v).replace(",", ""))))
    except (TypeError, ValueError):
        return "NULL"


def sql_dec(v) -> str:
    if v is None or pd.isna(v):
        return "NULL"
    try:
        return f"{float(str(v).replace(',', '')):.4f}"
    except (TypeError, ValueError):
        return "NULL"


def main() -> None:
    print(f"Reading {XLSX}")
    state_df = pd.read_excel(XLSX, sheet_name="Data")
    state_df = state_df[state_df["Level"] == "STATE"].copy()

    # We only need Total/Rural/Urban populations per state for the UPDATE.
    state_pop: dict[str, dict[str, int]] = {}
    for _, r in state_df.iterrows():
        seed_name = XLSX_NAME_TO_SEED_NAME.get(str(r["Name"]).upper().strip())
        if not seed_name:
            continue
        d = state_pop.setdefault(seed_name, {})
        d[r["TRU"]] = int(r["TOT_P"])

    print(f"Reading {CSV}")
    df = pd.read_csv(CSV, low_memory=False)

    # ------------- Districts -------------
    dists = df.drop_duplicates(subset=["district_key"]).copy()
    district_rows: list[str] = []
    district_id_for_key: dict[str, str] = {}
    skipped_districts = 0
    for _, r in dists.iterrows():
        m = DIST_RX.match(str(r["District"]))
        if not m:
            skipped_districts += 1
            continue
        scode = int(m.group("scode"))
        dcode = int(m.group("dcode"))
        dname = m.group("dname").strip()
        sname = m.group("sname").strip()
        parent = STATE_CODE_TO_ID.get(scode)
        if not parent:
            skipped_districts += 1
            continue

        new_id = f"gr-cen-d-{scode:02d}-{dcode:02d}"
        new_code = f"IN-DST-{scode:02d}-{dcode:02d}"
        district_id_for_key[str(r["district_key"])] = new_id

        # urban_population_pct from CSV's Rural+Urban (some are NA)
        rural = r.get("Rural")
        urban = r.get("Urban")
        try:
            r_int = int(float(str(rural).replace(",", ""))) if pd.notna(rural) and str(rural) not in ("NA",) else None
            u_int = int(float(str(urban).replace(",", ""))) if pd.notna(urban) and str(urban) not in ("NA",) else None
            if r_int is not None and u_int is not None and (r_int + u_int) > 0:
                urban_pct = round(u_int / (r_int + u_int) * 100, 2)
            else:
                urban_pct = None
        except Exception:
            urban_pct = None

        district_rows.append(
            "(" + ", ".join([
                sql_str(new_id),
                sql_str(dname),
                sql_str(new_code),
                "'district'",
                sql_str(parent),
                sql_str(sname),
                sql_str(dname),
                sql_int(r["Persons"]),
                sql_dec(urban_pct) if urban_pct is not None else "NULL",
                "'middle'",   # default income_class; can be tuned per-district later
            ]) + ")"
        )

    # ------------- Pincodes -------------
    pin_rows: list[str] = []
    seen_pins: set[str] = set()
    skipped_pins = 0
    for _, r in df.iterrows():
        try:
            pin = str(int(r["pincode"])).zfill(6)
        except (TypeError, ValueError):
            skipped_pins += 1
            continue
        if pin in seen_pins:
            continue
        seen_pins.add(pin)

        parent_id = district_id_for_key.get(str(r["district_key"]))
        if not parent_id:
            skipped_pins += 1
            continue

        m = DIST_RX.match(str(r["District"]))
        sname = m.group("sname").strip() if m else None
        dname = m.group("dname").strip() if m else None

        new_id = f"gr-cen-p-{pin}"
        new_code = f"IN-PIN-{pin}"
        pin_rows.append(
            "(" + ", ".join([
                sql_str(new_id),
                sql_str(f"Pincode {pin}"),
                sql_str(new_code),
                "'pincode'",
                sql_str(parent_id),
                sql_str(sname),
                sql_str(dname),
                sql_str(pin),
                sql_int(r["Persons"]),   # district pop (data limit)
            ]) + ")"
        )

    # ------------- Important Towns (level=taluk) -------------
    town_rows: list[str] = []
    skipped_towns = 0
    for _, r in dists.iterrows():
        parent_id = district_id_for_key.get(str(r["district_key"]))
        if not parent_id:
            continue
        m = DIST_RX.match(str(r["District"]))
        sname = m.group("sname").strip() if m else None
        dname = m.group("dname").strip() if m else None
        scode = int(m.group("scode")) if m else 0
        dcode = int(m.group("dcode")) if m else 0
        for rank in (1, 2, 3):
            name = r.get(f"Imp.Town.{rank}.Name")
            pop = r.get(f"Imp.Town.{rank}.Population")
            if pd.isna(name) or str(name).strip() in ("", "NA", "-"):
                continue
            town_name = str(name).strip()[:200]
            new_id = f"gr-cen-t-{scode:02d}-{dcode:02d}-{rank}"
            new_code = f"IN-TWN-{scode:02d}-{dcode:02d}-{rank}"
            town_rows.append(
                "(" + ", ".join([
                    sql_str(new_id),
                    sql_str(town_name),
                    sql_str(new_code),
                    "'taluk'",
                    sql_str(parent_id),
                    sql_str(sname),
                    sql_str(dname),
                    sql_int(pop),
                ]) + ")"
            )

    # ------------- Build the SQL file -------------
    print("Writing", OUT)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8") as f:
        f.write("-- =============================================================\n")
        f.write("-- DemandIQ Seed: 003 Census 2011 Geographic Backfill\n")
        f.write("-- Source: Census 2011 Primary Census Abstract (state) + consolidated\n")
        f.write("--         pincode-district master.\n")
        f.write("-- Adds: real Census state populations, 568 districts, 17,239 pincodes,\n")
        f.write("--       1,458 important towns. Plays nicely with 001_geo_regions.sql.\n")
        f.write("-- Pincode population is the parent district total (data limitation,\n")
        f.write("-- documented in README).\n")
        f.write("-- =============================================================\n")
        f.write("USE demandiq;\n\n")

        # 1) UPDATE existing seeded states to Census 2011 totals.
        f.write("-- ==== State population overwrite (Census 2011 truth) ====\n")
        for seed_name, pops in sorted(state_pop.items()):
            total = pops.get("Total")
            rural = pops.get("Rural")
            urban = pops.get("Urban")
            if total is None:
                continue
            if rural is not None and urban is not None and (rural + urban) > 0:
                upct = round(urban / (rural + urban) * 100, 2)
                f.write(
                    f"UPDATE geo_regions SET population = {total}, "
                    f"urban_population_pct = {upct} "
                    f"WHERE level='state' AND name = {sql_str(seed_name)};\n"
                )
            else:
                f.write(
                    f"UPDATE geo_regions SET population = {total} "
                    f"WHERE level='state' AND name = {sql_str(seed_name)};\n"
                )
        f.write("\n")

        # 2) Districts
        f.write(f"-- ==== Districts ({len(district_rows)} rows) ====\n")
        f.write(
            "INSERT IGNORE INTO geo_regions\n"
            "  (id, name, code, level, parent_id, state_name, district_name, "
            "population, urban_population_pct, income_class)\nVALUES\n"
        )
        f.write(",\n".join(district_rows))
        f.write(";\n\n")

        # 3) Pincodes
        f.write(f"-- ==== Pincodes ({len(pin_rows)} rows) ====\n")
        # Chunk inserts for MySQL packet-size sanity (~1000 rows per statement).
        CHUNK = 1000
        for i in range(0, len(pin_rows), CHUNK):
            f.write(
                "INSERT IGNORE INTO geo_regions\n"
                "  (id, name, code, level, parent_id, state_name, district_name, "
                "pincode, population)\nVALUES\n"
            )
            f.write(",\n".join(pin_rows[i:i + CHUNK]))
            f.write(";\n\n")

        # 4) Important towns at level=taluk
        f.write(f"-- ==== Important Towns at level=taluk ({len(town_rows)} rows) ====\n")
        f.write(
            "INSERT IGNORE INTO geo_regions\n"
            "  (id, name, code, level, parent_id, state_name, district_name, "
            "population)\nVALUES\n"
        )
        f.write(",\n".join(town_rows))
        f.write(";\n")

    print(
        f"Done. districts={len(district_rows)} (skipped {skipped_districts}), "
        f"pincodes={len(pin_rows)} (skipped {skipped_pins}), "
        f"towns={len(town_rows)} (skipped {skipped_towns})"
    )


if __name__ == "__main__":
    main()
