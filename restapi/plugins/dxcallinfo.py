#
# Helper module (no execute): finds the dxcc prefix of a callsign.
# Gets the plugin facade api as parameter (restapi docs/plugin-api.md).
#
class DxCallInfo:

    def __init__(self):
        pass

    @classmethod
    def split_call(cls, callsign):
        callsign=callsign.replace('-', '/').strip().upper()

        prefix=""
        postfix=""
        call_info=dict()

        call_info['complete']=callsign

        parts=callsign.split('/')
        if len(parts)==3:
            prefix=parts[0]
            callsign=parts[1]
            postfix=parts[2]

        if len(parts)==2:
            if len(parts[0]) < len(parts[1]):
                prefix=parts[0]
                callsign=parts[1]
            else:
                callsign=parts[0]
                postfix=parts[1]

        call_info['prefix']=prefix
        call_info['call']=callsign
        call_info['postfix']=postfix
        return call_info

    @classmethod
    def get_dxinfo_by_call(cls, api, callsign):
        call_info=DxCallInfo.split_call(callsign)

        # look for the complete call, then for the call without the last characters
        dxinfo=DxCallInfo.get_prefix_by_call(api, call_info['complete'])
        if dxinfo!=None:
            return dxinfo

        for x in range(1, len(call_info['complete'])):
            part=call_info['complete'][:x*-1]
            dxinfo=DxCallInfo.get_prefix_by_call(api, part)
            if dxinfo!=None:
                return dxinfo

        return None

    @classmethod
    def get_prefix_by_call(cls, api, call):
        fetch=f"""
        <restapi type="select">
            <table name="log_dxcc_prefixes"/>
            <filter>
                <condition field="id" value="{api.db.escape(call)}" operator="="/>
            </filter>
        </restapi>
        """
        rs=api.db.fetchxml(fetch, fetch_mode=1)
        result=rs.get_result()
        rs.close()
        return result
