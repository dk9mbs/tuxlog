import unittest

from config import CONFIG
from core.appinfo import AppInfo
from core.plugin import Plugin, call_plugin
from services.plugin_api import PluginApi
from tuxlog_set_band import execute

class TestSetBand(unittest.TestCase):
    def setUp(self):
        AppInfo.init(__name__, CONFIG['default'])
        Plugin.register_api(PluginApi)
        session_id=AppInfo.login("root","password")
        self.context=AppInfo.create_context(session_id)

    def _band(self, frequency):
        record={"frequency": {"value": frequency}}
        call_plugin(execute, self.context, {"type": "before", "cancel": False}, {"data": record})
        return record['band_id']['value']

    def test_20m(self):
        self.assertEqual(self._band("14.075"), 90)

    def test_40m(self):
        self.assertEqual(self._band("7.075"), 70)

    def test_no_band(self):
        self.assertEqual(self._band("0.075"), None)

    def tearDown(self):
        AppInfo.save_context(self.context, True)
        AppInfo.logoff(self.context)


if __name__ == '__main__':
    unittest.main()
