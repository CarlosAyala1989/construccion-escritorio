from rf_test_support import RFTestCase
from src.core.local_crypto import is_encrypted_local_payload, decrypt_local_payload


class RF16FunctionalTests(RFTestCase):
    def test_migra_bitacora_historica_sin_perder_identidad_ni_estado(self):
        connection = self.db.get_sqlite()
        connection.execute("""INSERT INTO local_audit_log
            (id,user_id,user_name,action,details,status,workspace_id,synced)
            VALUES ('historico','operador','Ana','CAPTURA','folio anterior','SUCCESS','espacio-1',0)""")
        connection.commit()
        connection.close()
        self.db._init_sqlite()
        row = self.audit_rows()[0]
        self.assertEqual(row["id"], "historico")
        self.assertTrue(is_encrypted_local_payload(row["details"]))
        self.assertEqual(decrypt_local_payload(row["details"])["details"], "folio anterior")
        self.assertEqual(row["synced"], 0)
        before = row["details"]
        self.db._init_sqlite()
        self.assertEqual(self.audit_rows()[0]["details"], before)
