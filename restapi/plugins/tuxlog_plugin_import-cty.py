from tuxlog_lib_cty import CtyImport

#
# textfileimport_cty post before (/api/v1.0/import/cty): imports a cty.dat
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
    imp=CtyImport(api, __after_read_country, __after_read_prefix)
    imp.parse(content)
    api.process.set_status_info(f"Ready!")

def __after_read_country(api, dxcc):
    api.process.set_status_info(f"Importing {dxcc['country']}")

    rs=api.db.by_alias("log_dxcc", id=dxcc['id'], type="select", run_as_system=True)
    if rs.get_result()==[]:
        api.db.by_alias("log_dxcc", data=dxcc, type="insert", run_as_system=True)

def __after_read_prefix(api, dxcc, dxcc_prefix):
    rs=api.db.by_alias("log_dxcc_prefixes", id=dxcc_prefix['id'], type="select", run_as_system=True)
    if rs.get_result()==[]:
        api.db.by_alias("log_dxcc_prefixes", data=dxcc_prefix, type="insert", run_as_system=True)
