from unittest.mock import Mock
from rf_test_support import RFTestCase, RemoteAuditConnection


class RF17AcceptanceTests(RFTestCase):
    def test_fallo_remoto_conserva_bitacora_y_reintento_es_idempotente(self):
        self.db.create_audit_log("operador", "Ana", "CAPTURA", "folio offline")
        original = self.audit_rows()[0]
        remote = RemoteAuditConnection(fail=True)
        self.replace(self.db, "get_mysql", Mock(return_value=remote))
        with self.assertLogs("src.database.sqlite_manager", level="WARNING"):
            self.assertEqual(self.db.sync_pending_logs(), 0)
        self.assertEqual(self.audit_rows()[0]["synced"], 0)
        self.assertEqual(self.audit_rows()[0]["details"], original["details"])
        remote.fail = False
        self.assertEqual(self.db.sync_pending_logs(), 1)
        # Simula pérdida de confirmación local después de un commit remoto.
        connection = self.db.get_sqlite()
        connection.execute("UPDATE local_audit_log SET synced=0")
        connection.commit()
        connection.close()
        self.assertEqual(self.db.sync_pending_logs(), 1)
        self.assertEqual(len(remote.rows), 1)
        self.assertTrue(all("ON DUPLICATE KEY UPDATE" in sql for sql, _ in remote.executions))
