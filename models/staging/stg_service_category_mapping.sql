with source as (

    select * from {{ ref('raw_service_category_mapping') }}

),

renamed as (

    select
        service_code,
        service_category,
        service_group

    from source

)

select * from renamed
