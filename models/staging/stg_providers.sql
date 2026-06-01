with source as (

    select * from {{ source('raw', 'providers') }}

),

renamed as (

    select
        provider_id,
        provider_name,
        provider_type,
        facility_flag,
        region as provider_region

    from source

)

select * from renamed
