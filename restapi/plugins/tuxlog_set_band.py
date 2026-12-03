#
# log_logs insert before: sets band_id from the frequency
#
def __validate(params):
    if 'data' not in params:
        return False
    if 'frequency' not in params['data']:
        return False

    return True

def execute(context, plugin_context, params, api):
    if not __validate(params):
        api.log.warning(f"Missings params")
        return

    if 'band_id' in params['data']:
        api.log.warning(f"band already set!")
        return

    params['data']['band_id']={"value":None}
    value=api.db.escape(params['data']['frequency']['value'])

    fetch=f"""
    <restapi type="select">
        <table name="log_bands"/>
        <filter>
            <condition field="frequency_min" operator="leq" value="{value}"/>
            <condition field="frequency_max" operator="geq" value="{value}"/>
        </filter>
    </restapi>
    """
    rs=api.db.fetchxml(fetch, run_as_system=True, fetch_mode=0)

    if rs.get_result()==None or len(rs.get_result()) == 0:
        api.log.warning(f"Band not found {value}")
        return

    params['data']['band_id']['value']=rs.get_result()[0]['id']
