import unittest

from config import CONFIG
from core.appinfo import AppInfo
from core.plugin import Plugin, call_plugin
from core.exceptions import RestApiBadRequest
from services.plugin_api import PluginApi
from tuxlog_action_dxcc import execute

class TestActionDxcc(unittest.TestCase):
    def setUp(self):
        AppInfo.init(__name__, CONFIG['default'])
        Plugin.register_api(PluginApi)
        session_id=AppInfo.login("root","password")
        self.context=AppInfo.create_context(session_id)

    def test_dl_call(self):
        params={"input": {"call": "dk9mbs"}, "output": {}}
        call_plugin(execute, self.context, {}, params)
        self.assertEqual(params['output']['dxcc'], "DL")
        self.assertEqual(params['output']['itu_zone'], 28)
        self.assertEqual(params['output']['cq_zone'], 14)

    def test_k_call(self):
        params={"input": {"call": "ag5zl"}, "output": {}}
        call_plugin(execute, self.context, {}, params)
        self.assertEqual(params['output']['dxcc'], "K")

    def test_via_action(self):
        output=Plugin.execute_action(self.context, "tuxlog_get_dxcc_info", {"call": "dk9mbs"})
        self.assertEqual(output['dxcc'], "DL")

    def test_missing_call(self):
        with self.assertRaises(RestApiBadRequest):
            call_plugin(execute, self.context, {}, {"input": {}, "output": {}})

    def tearDown(self):
        AppInfo.save_context(self.context, True)
        AppInfo.logoff(self.context)


if __name__ == '__main__':
    unittest.main()
