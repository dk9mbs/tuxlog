import unittest

from config import CONFIG
from core.appinfo import AppInfo
from core.context import ContextProxy
from core.plugin import Plugin, call_plugin
from services.plugin_api import PluginApi
from dxcallinfo import DxCallInfo
from tuxlog_set_dxcc import execute

class TestDxCallInfo(unittest.TestCase):
    def setUp(self):
        AppInfo.init(__name__, CONFIG['default'])
        Plugin.register_api(PluginApi)
        session_id=AppInfo.login("root","password")
        self.context=AppInfo.create_context(session_id)
        self.api=Plugin.create_api(self.context, ContextProxy(self.context), {}, __name__)

    def test_dxcall_dl(self):
        info=DxCallInfo.get_dxinfo_by_call(self.api, "DK9MBS")
        self.assertEqual(info['dxcc_id'].upper(), "DL")
        self.assertEqual(info['itu_zone'], 28)
        self.assertEqual(info['cq_zone'], 14)

        info=DxCallInfo.get_dxinfo_by_call(self.api, "DL4AC")
        self.assertEqual(info['dxcc_id'].upper(), "DL")

    def test_dxcall_dl_with_pre_and_post(self):
        info=DxCallInfo.get_dxinfo_by_call(self.api, "oz/DK9MBS/p")
        self.assertEqual(info['dxcc_id'].upper(), "OZ")
        self.assertEqual(info['itu_zone'], 18)
        self.assertEqual(info['cq_zone'], 14)

    def test_dxcall_us(self):
        info=DxCallInfo.get_dxinfo_by_call(self.api, "AG5ZL")
        self.assertEqual(info['dxcc_id'].upper(), "K")

    def test_dxcall_unknown(self):
        info=DxCallInfo.get_dxinfo_by_call(self.api, "XXXXXXXXXX")
        self.assertEqual(info, None)

    def test_dxcall_quote(self):
        # values are escaped in the fetchxml
        info=DxCallInfo.get_dxinfo_by_call(self.api, 'DK"<9MBS')
        self.assertEqual(info['dxcc_id'].upper(), "DL")

    def test_split_call(self):
        info=DxCallInfo.split_call("oz-dk9mbs/p")
        self.assertEqual((info['prefix'], info['call'], info['postfix']), ("OZ", "DK9MBS", "P"))

    def test_plugin_dl_call(self):
        params={"data": {"yourcall": {"value": "dk9mbs"}}}
        call_plugin(execute, self.context, {}, params)
        self.assertEqual(params['data']['dxcc']['value'], "DL")
        self.assertEqual(params['data']['cq']['value'], 14)

    def test_plugin_empty_call(self):
        params={"data": {"yourcall": {"value": None}}}
        call_plugin(execute, self.context, {}, params)
        self.assertEqual(params['data']['dxcc']['value'], None)

    def tearDown(self):
        AppInfo.save_context(self.context, True)
        AppInfo.logoff(self.context)


if __name__ == '__main__':
    unittest.main()
