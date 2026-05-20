with claims as (

    select * from {{ ref('stg_claim_lines') }}

),

providers as (

    select * from {{ ref('stg_providers') }}

),

service_categories as (

    select * from {{ ref('stg_service_category_mapping') }}

),

enriched as (

    select
        claims.claim_id,
        claims.claim_line_id,
        claims.member_id,
        claims.provider_id,
        claims.service_code,
        coalesce(service_categories.service_category, 'Unmapped') as service_category,
        coalesce(service_categories.service_group, 'Unmapped') as service_group,
        claims.service_date,
        claims.paid_date,
        claims.incurred_month,
        claims.paid_month,
        claims.paid_amount,
        claims.claim_status,
        claims.lob,
        providers.provider_name,
        providers.provider_type,
        providers.facility_flag,
        providers.provider_region,

        case
            when claims.claim_status in ('paid', 'adjusted') then true
            else false
        end as finalized_paid_flag,

        case
            when claims.claim_status = 'adjusted' then true
            else false
        end as adjustment_flag,

        case
            when claims.paid_date < claims.service_date then true
            else false
        end as paid_before_service_flag,

        case
            when service_categories.service_code is null then true
            else false
        end as unmapped_service_code_flag

    from claims

    left join providers
        on claims.provider_id = providers.provider_id

    left join service_categories
        on claims.service_code = service_categories.service_code

)

select * from enriched
