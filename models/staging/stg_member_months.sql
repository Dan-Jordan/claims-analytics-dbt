with source as (

    select * from {{ ref('raw_member_months') }}

),

renamed as (

    select
        member_id,
        cast(eligibility_month as date) as eligibility_month,
        lob,
        region,
        age_band,
        eligible_flag

    from source

)

select * from renamed
