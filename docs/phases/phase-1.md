# Phase archive: Phase 1

> Archived verbatim from CLAUDE.md on 2026-07-13 as part of the Phase 1 wrap-up.
> This is a historical record — current project state, conventions, and the
> living Decisions log are in [CLAUDE.md](../../CLAUDE.md).

---

## Phase 1 — Complete ✓

**Goal:** Extend the finished base project with four production dbt practices — macros, exposures, sources, and lineage/impact-analysis fluency — without changing any model's output.

**Built:**
- `macros/finalized_paid_filter.sql` — encapsulates the finalized-paid WHERE clause; both mart models call `{{ finalized_paid_filter() }}` instead of repeating the inline filter
- `pmpm_dashboard` exposure in `_marts.yml` — declares `mart_pmpm_by_lob` as the source for a downstream dashboard; appears as a terminal node in the lineage DAG
- `sources:` block in `_staging.yml` — all four raw seeds declared under the source name `raw`; all four staging models switched from `{{ ref('raw_...') }}` to `{{ source('raw', '...') }}`
- Generic test argument syntax modernized across `_staging.yml` and `_marts.yml` (arguments nested under explicit `arguments:`), clearing dbt deprecation warnings

**Verified:**
- `dbt build` passes cleanly after each change; build output reports `4 sources` alongside models, seeds, and tests
- Full DAG traced in `dbt docs serve`: green source nodes → staging → intermediate → facts/dims → marts → orange `pmpm_dashboard` exposure terminal node
- Impact analysis via `dbt ls --select int_claim_lines_enriched+` confirmed `fct_claim_lines`, `mart_monthly_paid_claims`, `mart_pmpm_by_lob`, the exposure, and all attached tests appear as downstream nodes — one command shows the full blast radius of a change

**Design decisions:** (all recorded in the Decisions log)
- Macro over duplicated WHERE clauses — a business rule change is a single-file edit
- Exposure declared in `_marts.yml` — makes the downstream consumer visible in lineage
- `source()` over `ref()` for raw seeds — registers raw inputs formally; in production only the two reference tables would remain seeds
- Source declarations require `schema: main` (DuckDB's default schema) and `identifier:` mapping (seeds land under their full filename)

**Risks / gotchas:** (recorded in Follow-ups)
- Seeds-as-sources makes each raw object appear twice in the lineage graph (grey orphaned seed node + green source node for the same table) — a visual artifact, resolved on the prod target in Phase 6 when raw tables are genuinely loaded
- Without `schema: main` on the source block, dbt errors looking for a nonexistent `raw` schema — the failure mode is non-obvious because the source *name* is `raw`

Reference: [dbt node selection syntax](https://docs.getdbt.com/reference/node-selection/syntax)
