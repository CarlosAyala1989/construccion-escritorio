from rf_test_support import RFTestCase
from src.core.local_crypto import encrypt_local_payload


class RF17UnitTests(RFTestCase):
    def test_sobre_incompleto_no_puede_enviarse_como_auditoria(self):
        with self.assertRaisesRegex(ValueError, "incompleta"):
            self.db._read_audit_log_payload({"details": encrypt_local_payload({"action": "CAPTURA"})})
        self.assertEqual(self.db.sync_pending_logs(), 0)
