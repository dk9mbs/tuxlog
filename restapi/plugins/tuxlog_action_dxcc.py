from dxcallinfo import DxCallInfo

#
# Action tuxlog_get_dxcc_info: dxcc, itu and cq zone of a callsign
# input: call
#
def config():
    return {"raise_exception": True}

def execute(context, plugin_context, params, api):
    call=params.get('input', {}).get('call')
    if call==None or str(call).strip()=="":
        raise api.errors.BadRequest("missing input: call")

    info=DxCallInfo.get_dxinfo_by_call(api, str(call))
    params['output']['dxcc']=""
    params['output']['cq_zone']=""
    params['output']['itu_zone']=""
    if info==None:
        return

    params['output']['dxcc']=info['dxcc_id']
    params['output']['itu_zone']=info['itu_zone']
    params['output']['cq_zone']=info['cq_zone']
