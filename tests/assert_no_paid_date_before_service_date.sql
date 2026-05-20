select *

from {{ ref('fct_claim_lines') }}

where finalized_paid_flag = true
  and paid_date < service_date
