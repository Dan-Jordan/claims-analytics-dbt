select
    claim_line_id,
    count(*) as row_count

from {{ ref('fct_claim_lines') }}

group by claim_line_id

having count(*) > 1
