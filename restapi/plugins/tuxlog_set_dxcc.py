from dxcallinfo import DxCallInfo

#
# log_logs insert before: sets dxcc, itu and cq zone from yourcall
#
def __validate(params):
    if 'data' not in params:
        return False
    if 'yourcall' not in params['data']:
        return False

    return True

def execute(context, plugin_context, params, api):
    if not __validate(params):
        api.log.warning(f"Missings params")
        return

    callsign=params['data']['yourcall']['value']

    params['data']['dxcc']={"value": None}
    params['data']['cq']={"value": None}
    params['data']['itu']={"value": None}
    if callsign==None:
        return

    info=DxCallInfo.get_dxinfo_by_call(api, str(callsign))
    if info==None:
        return

    params['data']['dxcc']['value']=info['dxcc_id']
    params['data']['itu']['value']=info['itu_zone']
    params['data']['cq']['value']=info['cq_zone']
