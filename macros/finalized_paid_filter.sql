{% macro finalized_paid_filter() %}
    finalized_paid_flag = true
    and paid_before_service_flag = false
{% endmacro %}
