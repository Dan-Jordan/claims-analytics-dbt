with source as (

    select * from {{ source('raw', 'service_category_mapping') }}

),

renamed as (

    select
        service_code,
        service_category,
        service_group

    from source

)

select * from renamed
