from tuxlog_lib_adifparserlib import AdifParserLib
from tuxlog_lib_adifmapping import AdifMappingTools

#
# textfileimport_adif post before (/api/v1.0/import/adif): imports an adif file into log_logs
#
def __validate(params):
    if 'data' not in params:
        return False

    if 'content' not in params['data']:
        return False

    return True

def execute(context, plugin_context, params, api):
    if not __validate(params):
        api.log.warning(f"Missings params")
        return

    content=params['data']['content']

    fetch=f"""
    <restapi type="select">
    <table name="log_data_exchange_fields"/>
    <filter>
        <condition field="converter_id" operator="eq" value="adif_v2"/>
    </filter>
    </restapi>
    """
    rs=api.db.fetchxml(fetch, run_as_system=True, fetch_mode=0)
    mapping=rs.get_result()

    @AdifParserLib
    def parser(*args, **kwargs):
        mapped_rec=AdifMappingTools.map(args[0],mapping)
        api.process.set_status_info(f"{args[0]}")
        api.db.by_alias("log_logs", data=mapped_rec, type="insert", run_as_system=True)

    parser( content, 0 )

    api.process.set_status_info(f"Ready!")
