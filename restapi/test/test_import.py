import unittest
import importlib

from config import CONFIG
from core.appinfo import AppInfo
from core.context import ContextProxy
from core.plugin import Plugin, call_plugin
from services.plugin_api import PluginApi

import_cty=importlib.import_module("tuxlog_plugin_import-cty")
import_adif=importlib.import_module("tuxlog_plugin_import-adif")

PREFIX="Q9"
CALL="Q9TST"
LOGBOOK="oz/dk9mbs"

CTY=f"""Tuxlog Testland:          14:  28:  EU:   51.00:   -10.00:    -1.0:  {PREFIX}:
    {PREFIX},=Q9ABC;
"""

ADIF=f"""tuxlog test <eoh>
<CALL:{len(CALL)}>{CALL} <QSO_DATE:8>20261203 <TIME_ON:6>120000 <FREQ:6>14.072 <MODE:5>PSK31 <RST_SENT:3>599 <RST_RCVD:3>579 <STATION_CALLSIGN:{len(LOGBOOK)}>{LOGBOOK} <eor>
"""

#
# textfileimport_cty and textfileimport_adif (plugins in the new form)
#
class TestImport(unittest.TestCase):
    def setUp(self):
        AppInfo.init(__name__, CONFIG['default'])
        Plugin.register_api(PluginApi)
        session_id=AppInfo.login("root","password")
        self.context=AppInfo.create_context(session_id)
        self.api=Plugin.create_api(self.context, ContextProxy(self.context), {}, __name__)
        self._cleanup()

    def tearDown(self):
        self._cleanup()
        AppInfo.save_context(self.context, True)
        AppInfo.logoff(self.context)

    def _cleanup(self):
        for table, field, value in [("log_logs", "yourcall", CALL),
                ("log_dxcc_prefixes", "dxcc_id", PREFIX), ("log_dxcc", "id", PREFIX)]:
            self.api.db.fetchxml(f"""<restapi type="delete"><table name="{table}"/>
                <filter><condition field="{field}" value="{value}"/></filter></restapi>""", run_as_system=True)

    def _get(self, table, field, value):
        return self.api.db.fetchxml(f"""<restapi type="select"><table name="{table}"/>
            <filter><condition field="{field}" value="{value}"/></filter></restapi>""", fetch_mode=0).get_result()

    def test_import_cty(self):
        call_plugin(import_cty.execute, self.context, {"process_id": "test"}, {"data": {"content": CTY}})

        dxcc=self._get("log_dxcc", "id", PREFIX)
        self.assertEqual(len(dxcc), 1)
        self.assertEqual(dxcc[0]['country'], "Tuxlog Testland")
        self.assertEqual(dxcc[0]['cq_zone'], 14)

        prefixes={p['id']: p['exact_match'] for p in self._get("log_dxcc_prefixes", "dxcc_id", PREFIX)}
        self.assertEqual(prefixes, {PREFIX: 0, "Q9ABC": 1})

        # a second import changes nothing
        call_plugin(import_cty.execute, self.context, {"process_id": "test"}, {"data": {"content": CTY}})
        self.assertEqual(len(self._get("log_dxcc_prefixes", "dxcc_id", PREFIX)), 2)

    def test_import_adif(self):
        call_plugin(import_cty.execute, self.context, {"process_id": "test"}, {"data": {"content": CTY}})
        call_plugin(import_adif.execute, self.context, {"process_id": "test"}, {"data": {"content": ADIF}})

        logs=self._get("log_logs", "yourcall", CALL)
        self.assertEqual(len(logs), 1)
        self.assertEqual(logs[0]['mode_id'], "PSK31")
        self.assertEqual(logs[0]['logbook_id'], LOGBOOK)
        self.assertEqual(logs[0]['rxrst'], 579)
        # set by the insert plugins tuxlog_set_band and tuxlog_set_dxcc
        self.assertEqual(logs[0]['band_id'], 90)
        self.assertEqual(logs[0]['dxcc'], PREFIX)

    def test_missing_content(self):
        call_plugin(import_adif.execute, self.context, {"process_id": "test"}, {"data": {}})
        call_plugin(import_cty.execute, self.context, {"process_id": "test"}, {})

if __name__ == '__main__':
    unittest.main()
