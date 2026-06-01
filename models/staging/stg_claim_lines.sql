with source as (

    select * from {{ source('raw', 'claim_lines') }}

),

renamed as (

    select
        claim_id,
        claim_line_id,
        member_id,
        nullif(provider_id, '') as provider_id,
        service_code,
        cast(service_date as date) as service_date,
        cast(paid_date as date) as paid_date,
        date_trunc('month', cast(service_date as date)) as incurred_month,
        date_trunc('month', cast(paid_date as date)) as paid_month,
        cast(paid_amount as decimal(18, 2)) as paid_amount,
        lower(claim_status) as claim_status,
        lob

    from source

)

select * from renamed
