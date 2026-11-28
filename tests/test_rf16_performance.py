from time import perf_counter
from rf_test_support import RFTestCase
from src.core.local_crypto import decrypt_local_payload


class RF16PerformanceTests(RFTestCase):
    def test_persiste_y_descifra_doscientas_bitacoras_offline(self):
        started = perf_counter()
        for index in range(200):
            self.db.create_audit_log("operador", "Ana", "CAPTURA", f"folio-{index}")
        rows = self.audit_rows()
        self.assertEqual(len(rows), 200)
        self.assertEqual({decrypt_local_payload(row["details"])["details"] for row in rows},
                         {f"folio-{index}" for index in range(200)})
        self.assertTrue(all(row["synced"] == 0 for row in rows))
        self.assertLess(perf_counter() - started, 15)
