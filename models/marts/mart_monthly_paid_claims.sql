select
    paid_month,
    lob,
    service_category,
    service_group,
    count(distinct claim_id) as claim_count,
    count(*) as claim_line_count,
    sum(paid_amount) as paid_claims_dollars

from {{ ref('fct_claim_lines') }}

where finalized_paid_flag = true
  and paid_before_service_flag = false

group by
    paid_month,
    lob,
    service_category,
    service_group
