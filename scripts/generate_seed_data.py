"""
Generate synthetic healthcare claims seed data for the dbt analytics engineering lab.

This script intentionally creates mostly clean data plus a small number of messy records
so that dbt tests have meaningful things to catch.

Run from the project root:

    python scripts/generate_seed_data.py
"""

from __future__ import annotations

import csv
import random
from dataclasses import dataclass
from datetime import date, timedelta
from pathlib import Path


RANDOM_SEED = 42
random.seed(RANDOM_SEED)


PROJECT_ROOT = Path(__file__).resolve().parents[1]
SEED_DIR = PROJECT_ROOT / "seeds"


LOB_VALUES = ["Commercial", "Medicare", "Medicaid"]
REGIONS = ["Mid-Atlantic", "Northeast", "Southeast"]
AGE_BANDS = ["0-17", "18-34", "35-49", "50-64", "65+"]
PROVIDER_TYPES = ["Facility", "Professional", "Ancillary"]
CLAIM_STATUSES = ["paid", "denied", "voided", "adjusted"]


@dataclass(frozen=True)
class ServiceCategory:
    service_code: str
    service_category: str
    service_group: str


SERVICE_CATEGORIES = [
    ServiceCategory("IP", "Inpatient", "Facility"),
    ServiceCategory("OP", "Outpatient", "Facility"),
    ServiceCategory("ER", "Emergency", "Facility"),
    ServiceCategory("PCP", "Primary Care", "Professional"),
    ServiceCategory("SPC", "Specialist", "Professional"),
    ServiceCategory("RX", "Pharmacy", "Pharmacy"),
    ServiceCategory("LAB", "Laboratory", "Ancillary"),
    ServiceCategory("IMG", "Imaging", "Ancillary"),
]


def month_starts(start: date, months: int) -> list[date]:
    values = []
    year = start.year
    month = start.month

    for _ in range(months):
        values.append(date(year, month, 1))
        month += 1
        if month == 13:
            month = 1
            year += 1

    return values


def add_months(input_date: date, months: int) -> date:
    year = input_date.year + ((input_date.month - 1 + months) // 12)
    month = ((input_date.month - 1 + months) % 12) + 1
    return date(year, month, 1)


def random_date_in_month(month_start: date) -> date:
    next_month = add_months(month_start, 1)
    days = (next_month - month_start).days
    return month_start + timedelta(days=random.randint(0, days - 1))


def write_csv(path: Path, rows: list[dict]) -> None:
    if not rows:
        raise ValueError(f"No rows to write for {path}")

    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


def build_providers(count: int = 24) -> list[dict]:
    rows = []

    for i in range(1, count + 1):
        provider_type = random.choice(PROVIDER_TYPES)
        rows.append(
            {
                "provider_id": f"P{i:04d}",
                "provider_name": f"Provider {i:04d}",
                "provider_type": provider_type,
                "facility_flag": "Y" if provider_type == "Facility" else "N",
                "region": random.choice(REGIONS),
            }
        )

    return rows


def build_member_months(member_count: int = 500, month_count: int = 24) -> list[dict]:
    rows = []
    months = month_starts(date(2024, 1, 1), month_count)

    for i in range(1, member_count + 1):
        member_id = f"M{i:05d}"
        lob = random.choices(LOB_VALUES, weights=[0.55, 0.30, 0.15], k=1)[0]
        region = random.choice(REGIONS)
        age_band = random.choice(AGE_BANDS)

        # Most members are eligible for most months, but not all.
        first_eligible_month = random.choice(months[:4])
        last_possible_month = months[-1]
        maybe_end_early = random.random() < 0.12

        if maybe_end_early:
            last_eligible_month = random.choice(months[12:])
        else:
            last_eligible_month = last_possible_month

        for eligibility_month in months:
            if first_eligible_month <= eligibility_month <= last_eligible_month:
                rows.append(
                    {
                        "member_id": member_id,
                        "eligibility_month": eligibility_month.isoformat(),
                        "lob": lob,
                        "region": region,
                        "age_band": age_band,
                        "eligible_flag": "Y",
                    }
                )

    return rows


def build_claim_lines(
    member_months: list[dict],
    providers: list[dict],
    min_claims: int = 9000,
    max_claims: int = 12000,
) -> list[dict]:
    rows = []

    member_ids = sorted({row["member_id"] for row in member_months})
    provider_ids = [row["provider_id"] for row in providers]
    member_lob_lookup = {}

    for row in member_months:
        member_lob_lookup.setdefault(row["member_id"], row["lob"])

    months = month_starts(date(2024, 1, 1), 24)
    claim_count = random.randint(min_claims, max_claims)

    for claim_num in range(1, claim_count + 1):
        member_id = random.choice(member_ids)
        lob = member_lob_lookup[member_id]
        claim_id = f"C{claim_num:07d}"

        service = random.choices(
            SERVICE_CATEGORIES,
            weights=[0.06, 0.22, 0.07, 0.22, 0.16, 0.16, 0.06, 0.05],
            k=1,
        )[0]

        status = random.choices(
            CLAIM_STATUSES,
            weights=[0.86, 0.06, 0.03, 0.05],
            k=1,
        )[0]

        service_month = random.choice(months)
        service_date = random_date_in_month(service_month)
        lag_days = random.choices(
            [15, 30, 45, 60, 90, 120, 180],
            weights=[0.25, 0.25, 0.20, 0.12, 0.08, 0.06, 0.04],
            k=1,
        )[0]
        paid_date = service_date + timedelta(days=lag_days)

        if status == "denied":
            paid_amount = 0.0
        elif status == "voided":
            paid_amount = 0.0
        elif status == "adjusted":
            paid_amount = round(random.uniform(-300, 300), 2)
        else:
            base_amount = {
                "IP": random.uniform(4000, 35000),
                "OP": random.uniform(300, 6000),
                "ER": random.uniform(800, 7000),
                "PCP": random.uniform(80, 300),
                "SPC": random.uniform(120, 650),
                "RX": random.uniform(15, 900),
                "LAB": random.uniform(20, 450),
                "IMG": random.uniform(150, 2500),
            }[service.service_code]
            paid_amount = round(base_amount, 2)

        rows.append(
            {
                "claim_id": claim_id,
                "claim_line_id": f"CL{claim_num:08d}",
                "member_id": member_id,
                "provider_id": random.choice(provider_ids),
                "service_code": service.service_code,
                "service_date": service_date.isoformat(),
                "paid_date": paid_date.isoformat(),
                "paid_amount": paid_amount,
                "claim_status": status,
                "lob": lob,
            }
        )

    # Add intentional data-quality issues for testing/learning.
    # 1. Duplicate claim line id.
    if len(rows) >= 2:
        duplicate = rows[0].copy()
        duplicate["claim_id"] = "C_DUPLICATE"
        duplicate["claim_line_id"] = rows[0]["claim_line_id"]
        rows.append(duplicate)

    # 2. Missing provider id.
    rows.append(
        {
            "claim_id": "C_BAD_PROVIDER_NULL",
            "claim_line_id": "CL_BAD_PROVIDER_NULL",
            "member_id": random.choice(member_ids),
            "provider_id": "",
            "service_code": "PCP",
            "service_date": "2025-02-15",
            "paid_date": "2025-03-20",
            "paid_amount": 150.00,
            "claim_status": "paid",
            "lob": "Commercial",
        }
    )

    # 3. Unknown service code.
    rows.append(
        {
            "claim_id": "C_UNKNOWN_SERVICE",
            "claim_line_id": "CL_UNKNOWN_SERVICE",
            "member_id": random.choice(member_ids),
            "provider_id": random.choice(provider_ids),
            "service_code": "UNK",
            "service_date": "2025-04-05",
            "paid_date": "2025-05-05",
            "paid_amount": 250.00,
            "claim_status": "paid",
            "lob": "Medicare",
        }
    )

    # 4. Paid date before service date.
    rows.append(
        {
            "claim_id": "C_BAD_DATE",
            "claim_line_id": "CL_BAD_DATE",
            "member_id": random.choice(member_ids),
            "provider_id": random.choice(provider_ids),
            "service_code": "OP",
            "service_date": "2025-06-15",
            "paid_date": "2025-06-01",
            "paid_amount": 500.00,
            "claim_status": "paid",
            "lob": "Medicaid",
        }
    )

    return rows


def build_service_category_mapping() -> list[dict]:
    return [
        {
            "service_code": item.service_code,
            "service_category": item.service_category,
            "service_group": item.service_group,
        }
        for item in SERVICE_CATEGORIES
    ]


def main() -> None:
    SEED_DIR.mkdir(exist_ok=True)

    providers = build_providers()
    member_months = build_member_months()
    claim_lines = build_claim_lines(member_months=member_months, providers=providers)
    service_mapping = build_service_category_mapping()

    write_csv(SEED_DIR / "raw_providers.csv", providers)
    write_csv(SEED_DIR / "raw_member_months.csv", member_months)
    write_csv(SEED_DIR / "raw_claim_lines.csv", claim_lines)
    write_csv(SEED_DIR / "raw_service_category_mapping.csv", service_mapping)

    print("Synthetic seed data generated:")
    print(f"  providers: {len(providers):,}")
    print(f"  member months: {len(member_months):,}")
    print(f"  claim lines: {len(claim_lines):,}")
    print(f"  service mappings: {len(service_mapping):,}")
    print(f"\nOutput directory: {SEED_DIR}")


if __name__ == "__main__":
    main()
