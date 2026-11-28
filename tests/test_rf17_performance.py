from time import perf_counter
from unittest.mock import Mock
from rf_test_support import RFTestCase, RemoteAuditConnection


class RF17PerformanceTests(RFTestCase):
    def test_sincroniza_doscientas_bitacoras_y_no_las_reenvia(self):
        for index in range(200):
            self.db.create_audit_log("operador", "Ana", "CAPTURA", f"folio-{index}")
        remote = RemoteAuditConnection()
        self.replace(self.db, "get_mysql", Mock(return_value=remote))
        started = perf_counter()
        self.assertEqual(self.db.sync_pending_logs(), 200)
        self.assertEqual(self.db.sync_pending_logs(), 0)
        self.assertEqual(len(remote.rows), 200)
        self.assertTrue(all(row["synced"] == 1 for row in self.audit_rows()))
        self.assertLess(perf_counter() - started, 15)
