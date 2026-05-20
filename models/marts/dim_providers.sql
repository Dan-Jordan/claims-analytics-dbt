select
    provider_id,
    provider_name,
    provider_type,
    facility_flag,
    provider_region

from {{ ref('stg_providers') }}
