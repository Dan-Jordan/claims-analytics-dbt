with paid_claims as (

    select
        paid_month,
        lob,
        sum(paid_amount) as paid_claims_dollars,
        count(distinct claim_id) as claim_count,
        count(*) as claim_line_count

    from {{ ref('fct_claim_lines') }}

    where finalized_paid_flag = true
      and paid_before_service_flag = false

    group by
        paid_month,
        lob

),

member_months as (

    select
        eligibility_month,
        lob,
        count(*) as member_months

    from {{ ref('fct_member_months') }}

    group by
        eligibility_month,
        lob

),

final as (

    select
        coalesce(paid_claims.paid_month, member_months.eligibility_month) as month,
        coalesce(paid_claims.lob, member_months.lob) as lob,
        coalesce(paid_claims.paid_claims_dollars, 0) as paid_claims_dollars,
        coalesce(member_months.member_months, 0) as member_months,
        coalesce(paid_claims.claim_count, 0) as claim_count,
        coalesce(paid_claims.claim_line_count, 0) as claim_line_count,

        case
            when coalesce(member_months.member_months, 0) = 0 then null
            else coalesce(paid_claims.paid_claims_dollars, 0) / member_months.member_months
        end as pmpm

    from paid_claims

    full outer join member_months
        on paid_claims.paid_month = member_months.eligibility_month
       and paid_claims.lob = member_months.lob

)

select * from final
