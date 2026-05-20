# Metric Dictionary

This file is intentionally written in plain English before using a formal semantic-layer tool.

## Paid Claims Dollars

**Definition:** Sum of `paid_amount` for finalized paid claim lines.

**Included claim statuses:**

- `paid`
- `adjusted`

**Excluded claim statuses:**

- `denied`
- `voided`

**Date basis:** `paid_month`, derived from `paid_date`.

**Grain of source:** claim line.

**Allowed dimensions:**

- LOB
- paid month
- service category
- service group
- provider type
- provider region

## Member Months

**Definition:** Count of eligible member-month rows.

**Included records:**

- `eligible_flag = 'Y'`

**Date basis:** `eligibility_month`.

**Grain of source:** member + eligibility month.

**Allowed dimensions:**

- LOB
- eligibility month
- region
- age band

## PMPM

**Definition:** Paid claims dollars divided by member months.

**Numerator:** Paid Claims Dollars.

**Denominator:** Member Months.

**Grain:** month + LOB.

**Important caveat:** In this starter model, claims use paid month and membership uses eligibility month. That is acceptable for a basic learning project, but a real healthcare finance model would require more careful alignment of incurred, paid, and eligibility time periods.
