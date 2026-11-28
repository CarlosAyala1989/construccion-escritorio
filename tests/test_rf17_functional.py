from unittest.mock import Mock
from rf_test_support import RFTestCase, RemoteAuditConnection, controller


class RF17FunctionalTests(RFTestCase):
    def test_reconexion_incluye_bitacoras_en_ciclo_automatico(self):
        self.db.create_audit_log("operador", "Ana", "CAPTURA", "folio offline")
        remote = RemoteAuditConnection()
        self.replace(self.db, "get_mysql", Mock(return_value=remote))
        self.replace(self.db, "get_config", Mock(return_value={}))
        self.replace(self.db, "get_google_credentials", Mock(return_value={}))
        result = controller._sync_offline_backlog()
        self.assertEqual(result, {"documents": 0, "logs": 1})
        self.assertEqual(len(remote.rows), 1)
        self.assertEqual(self.db.sync_pending_logs(), 0)
        self.assertEqual(len(remote.rows), 1)
