# Healthcare Claims Analytics Engineering Lab — CLAUDE.md

## Project overview

Synthetic healthcare claims analytics project built with dbt Core and DuckDB. The goal is a tested, documented dbt mart that calculates monthly PMPM (Per Member Per Month) by line of business.

Stack: Python · dbt Core · DuckDB · Git

## Environment setup

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install dbt
pip install dbt-duckdb

# 3. Generate synthetic seed data
python scripts/generate_seed_data.py

# 4. Copy the example profile and place it at C:\Users\<you>\.dbt\profiles.yml
#    Then edit the path to point to your local .duckdb file
```

## Key dbt commands

```powershell
dbt debug          # verify connection
dbt seed           # load CSV seed files into DuckDB
dbt build          # run seeds + models + tests in dependency order
dbt test           # run tests only
dbt run            # run models only (no tests)
dbt docs generate  # compile docs and lineage graph
dbt docs serve     # open docs at localhost:8080
```

Run a single model and its tests:
```powershell
dbt build --select mart_pmpm_by_lob
```

Run all models downstream of a change (the `+` selector):
```powershell
dbt build --select stg_claim_lines+
```

## Project structure

```
models/
  staging/          # materialized as views — rename and cast raw columns only
  intermediate/     # materialized as views — joins, enrichment, flags
  marts/            # materialized as tables — final facts, dims, and aggregates

seeds/              # CSV source data loaded via `dbt seed`
tests/              # custom singular tests (SQL files that return bad rows)
scripts/            # data generation only
metric_dictionary.md  # plain-English metric definitions (source of truth before code)
```

### Layer responsibilities

| Layer | Purpose | Materialization |
|---|---|---|
| `staging` | Rename, cast, light cleaning; one model per raw source | view |
| `intermediate` | Enrich via joins, add business-logic flags | view |
| `marts` | Aggregated facts, dims, and report-ready outputs | table |

### Model lineage (simplified DAG)

```
raw_claim_lines (seed)
  └─ stg_claim_lines
        └─ int_claim_lines_enriched ──── stg_providers
               │                    └─── stg_service_category_mapping
               └─ fct_claim_lines
                     ├─ mart_monthly_paid_claims
                     └─ mart_pmpm_by_lob ◄── fct_member_months ◄── stg_member_months

raw_providers (seed) ──► stg_providers ──► dim_providers
```

`ref()` calls in SQL are the mechanism that builds this graph. Every `{{ ref('model_name') }}` creates a dependency edge that dbt uses for ordering and for the lineage visualization.

## Testing approach

Two types of tests are in use:

**Schema tests** (defined in `_staging.yml` and `_marts.yml`):
- `not_null`, `unique`, `accepted_values`, `relationships` are built-in dbt generic tests
- These live alongside the model YAML rather than in separate files

**Singular tests** (in `tests/`):
- Plain SQL files that return rows when a data quality rule is violated
- A passing test returns zero rows
- See [tests/assert_no_duplicate_claim_line_ids.sql](tests/assert_no_duplicate_claim_line_ids.sql) as a pattern to follow

## Business logic notes

- **Finalized paid claims**: `claim_status IN ('paid', 'adjusted')` — captured by `finalized_paid_flag` in the intermediate model
- **PMPM numerator date basis**: `paid_month` (derived from `paid_date`)
- **PMPM denominator date basis**: `eligibility_month`
- **Exclusions from PMPM numerator**: `denied`, `voided`, and any row where `paid_before_service_flag = true`
- See [metric_dictionary.md](metric_dictionary.md) for full definitions before touching aggregation logic

---

## Developer follow-up: dbt macros, exposures, and lineage

The items below mark gaps in the current codebase that a developer should understand and address in order to work comfortably with non-trivial dbt projects.

---

### 1. dbt Macros — currently missing

**What they are:** Reusable Jinja functions defined in `macros/*.sql` that generate SQL fragments. They eliminate logic duplication and make business-rule changes a single-file edit.

**Where the problem exists today:** The filter `WHERE finalized_paid_flag = true AND paid_before_service_flag = false` is copy-pasted in two places:
- [models/marts/mart_monthly_paid_claims.sql](models/marts/mart_monthly_paid_claims.sql) (line 12–13)
- [models/marts/mart_pmpm_by_lob.sql](models/marts/mart_pmpm_by_lob.sql) (line 12–13)

**Follow-up task:** Create a `macros/` directory and write a macro — for example `finalized_paid_filter()` — that returns this WHERE clause. Replace the duplicated inline SQL with `{{ finalized_paid_filter() }}` in both mart models. Then run `dbt build` to confirm nothing breaks.

Reference: [dbt macro docs](https://docs.getdbt.com/docs/build/jinja-macros)

---

### 2. dbt Exposures — currently missing

**What they are:** Metadata blocks (defined in YAML) that declare which downstream consumers — dashboards, reports, BI tools, or applications — depend on specific dbt models. Exposures appear in the lineage graph and make it clear what breaks if a model changes.

**Where to add them:** Exposures belong in a `schema.yml` or dedicated `_exposures.yml` file at the project or marts level. The `mart_pmpm_by_lob` model is the terminal output that a reporting tool would consume; it is the natural candidate for a first exposure.

**Follow-up task:** Add an `exposures:` block to [models/marts/_marts.yml](models/marts/_marts.yml) (or a new `models/marts/_exposures.yml`) that documents `mart_pmpm_by_lob` as a reporting exposure. Include `type`, `maturity`, `owner`, and `depends_on` fields. Then run `dbt docs generate && dbt docs serve` and confirm the exposure appears in the lineage DAG.

Example structure to fill in:
```yaml
exposures:
  - name: pmpm_dashboard
    type: dashboard
    maturity: medium
    owner:
      name: <your name>
      email: <your email>
    description: >
      Monthly PMPM by LOB report consumed by finance team.
    depends_on:
      - ref('mart_pmpm_by_lob')
```

Reference: [dbt exposure docs](https://docs.getdbt.com/docs/build/exposures)

---

### 3. Lineage — present implicitly, not yet explored

**What it is:** dbt builds a Directed Acyclic Graph (DAG) from every `{{ ref() }}` call. This graph controls execution order, powers impact analysis ("what does changing this model break?"), and is visualized in `dbt docs serve`.

**Current state:** The lineage exists — every `ref()` in this project is a dependency edge — but it has not been explored or documented explicitly.

**Follow-up tasks:**

1. Run `dbt docs generate && dbt docs serve`, open the lineage graph, and trace the full path from `raw_claim_lines` seed through to `mart_pmpm_by_lob`. Take a screenshot or note the shape.

2. Practice impact analysis using dbt selectors. Before changing `int_claim_lines_enriched`, run:
   ```powershell
   dbt ls --select int_claim_lines_enriched+
   ```
   This lists every model downstream of that change. Understand why `fct_claim_lines`, `mart_monthly_paid_claims`, and `mart_pmpm_by_lob` all appear.

3. After adding exposures (see item 2 above), re-run `dbt docs serve` and confirm that exposures appear as terminal nodes in the DAG, visually connecting models to their consumers.

Reference: [dbt node selection syntax](https://docs.getdbt.com/reference/node-selection/syntax)

---

### 4. Sources — consider adding

**What they are:** `source()` declarations in YAML that formally register raw tables (seeds or external tables) as named inputs. This enables `dbt source freshness` checks and makes the lineage graph show seeds as proper source nodes rather than anonymous inputs.

**Current state:** Staging models use `{{ ref('raw_claim_lines') }}` etc., which works but treats seed tables as models rather than declared sources.

**Optional follow-up:** Add a `sources:` block to the staging YAML and replace the `ref()` calls in staging models with `{{ source('raw', 'claim_lines') }}`. This is not required for the project to function but is standard practice in production dbt projects.

Reference: [dbt sources docs](https://docs.getdbt.com/docs/build/sources)
