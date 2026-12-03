import unittest

from config import CONFIG
from core.appinfo import AppInfo
from core.plugin import Plugin, call_plugin
from core.exceptions import RestApiBadRequest, RestApiNotFound
from services.plugin_api import PluginApi
from tuxlog_combo_sources import execute

class TestComboSources(unittest.TestCase):
    def setUp(self):
        AppInfo.init(__name__, CONFIG['default'])
        Plugin.register_api(PluginApi)
        session_id=AppInfo.login("root","password")
        self.context=AppInfo.create_context(session_id)

    def _run(self, input):
        params={"input": input, "output": {}}
        call_plugin(execute, self.context, {}, params)
        return params['output']

    def test_combo_source(self):
        output=self._run({"table_name": "log_bands"})
        self.assertGreater(len(output['data_source']), 0)
        self.assertEqual(set(output['data_source'][0].keys()), {"id", "name"})
        names=[r['name'] for r in output['data_source']]
        self.assertEqual(names, sorted(names))

    def test_combo_source_filter(self):
        output=self._run({"table_name": "log_bands",
            "filter": """<filter type="and"><condition field="id" operator="eq" value="90"/></filter>"""})
        self.assertEqual([r['id'] for r in output['data_source']], [90])

    def test_unknown_table(self):
        with self.assertRaises(RestApiNotFound):
            self._run({"table_name": "no_such_table"})

    def test_missing_table_name(self):
        with self.assertRaises(RestApiBadRequest):
            self._run({})

    def tearDown(self):
        AppInfo.save_context(self.context, True)
        AppInfo.logoff(self.context)


if __name__ == '__main__':
    unittest.main()
