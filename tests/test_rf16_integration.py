from rf_test_support import RFTestCase
from src.core.local_crypto import decrypt_local_payload


class RF16IntegrationTests(RFTestCase):
    def test_sqlite_persiste_sobre_sin_identidad_o_detalles_legibles(self):
        self.db.create_audit_log("operador-privado", "Nombre Privado", "CAPTURA", "documento reservado",
                                 workspace_id="espacio-privado")
        rows = self.audit_rows()
        self.assertEqual(len(rows), 1)
        row = rows[0]
        self.assertEqual(row["action"], "ENCRYPTED")
        self.assertEqual(row["status"], "ENCRYPTED")
        for field in ("user_id", "user_name", "workspace_id"):
            self.assertIsNone(row[field])
        self.assertEqual(row["synced"], 0)
        self.assertNotIn(b"documento reservado", (self.root / "cola.db").read_bytes())
        self.assertEqual(decrypt_local_payload(row["details"])["details"], "documento reservado")
