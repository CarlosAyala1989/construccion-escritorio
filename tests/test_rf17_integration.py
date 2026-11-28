from unittest.mock import Mock
from rf_test_support import RFTestCase, RemoteAuditConnection


class RF17IntegrationTests(RFTestCase):
    def test_descifra_sqlite_y_envia_todos_los_campos_al_servidor(self):
        self.db.create_audit_log("operador", "Ana", "CAPTURA", "folio-42", "SUCCESS", "espacio-1")
        local = self.audit_rows()[0]
        remote = RemoteAuditConnection()
        self.replace(self.db, "get_mysql", Mock(return_value=remote))
        self.assertEqual(self.db.sync_pending_logs(), 1)
        values = remote.rows[local["id"]]
        self.assertEqual(values[1:7], ("operador", "Ana", "CAPTURA", "folio-42", "SUCCESS", "espacio-1"))
        self.assertEqual(self.audit_rows()[0]["synced"], 1)
