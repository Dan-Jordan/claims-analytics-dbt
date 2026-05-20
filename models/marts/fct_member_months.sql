select
    member_id,
    eligibility_month,
    lob,
    region,
    age_band,
    eligible_flag

from {{ ref('stg_member_months') }}
where eligible_flag = 'Y'
