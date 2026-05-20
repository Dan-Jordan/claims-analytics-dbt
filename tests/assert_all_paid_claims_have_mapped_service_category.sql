select *

from {{ ref('fct_claim_lines') }}

where finalized_paid_flag = true
  and unmapped_service_code_flag = true
