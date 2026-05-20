# Healthcare Claims Analytics Engineering Lab

This is a small synthetic analytics engineering project designed to help you learn:

- dbt
- Git/GitHub workflow
- staging/intermediate/mart modeling
- data tests
- documentation
- metric definitions
- semantic-layer thinking

The project uses synthetic healthcare claims, member-month, provider, and service-category mapping data.

## Project goal

Build a tested and documented dbt mart that calculates monthly PMPM by line of business.

Core metrics:

| Metric | Definition |
|---|---|
| Paid Claims Dollars | Sum of paid_amount for finalized paid claim lines, excluding denied and voided claims |
| Member Months | Count of eligible member-month records |
| PMPM | Paid Claims Dollars divided by Member Months |
| Claim Count | Count of distinct claims |
| Claim Line Count | Count of claim lines |

## Recommended setup

This starter project is designed for local learning using:

- Python
- dbt Core
- DuckDB
- Git
- VS Code or Cursor

## Step 1: Create and activate a virtual environment

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
```

Then activate again:

```powershell
.\.venv\Scripts\Activate.ps1
```

## Step 2: Install dbt with DuckDB support

```powershell
pip install dbt-duckdb
```

## Step 3: Generate the synthetic seed data

```powershell
python scripts/generate_seed_data.py
```

This creates:

```text
seeds/raw_claim_lines.csv
seeds/raw_member_months.csv
seeds/raw_providers.csv
seeds/raw_service_category_mapping.csv
```

## Step 4: Configure your dbt profile

dbt looks for a file called `profiles.yml` in your `.dbt` directory.

On Windows, this is usually:

```text
C:\Users\<your_user_name>\.dbt\profiles.yml
```

You can create it by copying the contents of `profiles.yml.example`.

Example:

```yaml
healthcare_claims_ae_lab:
  target: dev
  outputs:
    dev:
      type: duckdb
      path: C:\Projects\ae_lab\healthcare_claims.duckdb
      threads: 4
```

## Step 5: Confirm dbt can connect

```powershell
dbt debug
```

## Step 6: Load the CSV seed files

```powershell
dbt seed
```

## Step 7: Build the models and run tests

```powershell
dbt build
```

`dbt build` runs seeds, models, and tests together.

## Step 8: Generate and view dbt docs

```powershell
dbt docs generate
dbt docs serve
```

Then open the local URL shown in your terminal.

## Suggested learning workflow

Use Git branches even though this is a solo learning project.

Example:

```powershell
git checkout -b add-staging-models
# make changes
dbt build
git add .
git commit -m "Add staging models"
git push origin add-staging-models
```

Then open a pull request on GitHub.

## Suggested branch sequence

1. `initial-project-setup`
2. `generate-seed-data`
3. `add-staging-models`
4. `add-intermediate-models`
5. `add-marts`
6. `add-tests`
7. `add-documentation`
8. `add-metric-dictionary`

## Important modeling ideas

### Grain

Always ask: what does one row represent?

Examples:

| Model | Grain |
|---|---|
| `stg_claim_lines` | one row per claim line |
| `stg_member_months` | one row per member per eligibility month |
| `fct_claim_lines` | one row per finalized claim line |
| `mart_pmpm_by_lob` | one row per paid month and LOB |

### Date basis

Claims can be analyzed using different dates:

- service date
- incurred month
- paid date
- received date

This project uses `paid_month` for PMPM numerator timing.

### Semantic-layer thinking

Do not just calculate a number. Define it.

Example:

```text
Metric: PMPM
Definition: Paid Claims Dollars divided by Member Months
Numerator: finalized paid claim-line dollars
Denominator: eligible member months
Grain: paid month + LOB
Exclusions: denied claims and voided claims
```

## Current project status

This starter includes:

- Synthetic data generator
- dbt project file
- staging models
- intermediate model
- mart models
- schema tests
- custom data tests
- starter documentation

It is intentionally small and expandable.
