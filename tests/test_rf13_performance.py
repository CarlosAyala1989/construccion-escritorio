from time import perf_counter
from unittest.mock import Mock
from rf_test_support import RFTestCase, controller


class RF13PerformanceTests(RFTestCase):
    def test_sincroniza_cien_pendientes_en_un_ciclo_simulado(self):
        protected = self.protected_pdf()
        for index in range(100):
            identifier = self.db.add_to_queue(protected, f"acta-{index}.pdf", "espacio-1", "Obras")
            self.db.update_queue_item(identifier, status="PROCESSED")
        self.replace(self.db, "is_online", Mock(return_value=True))
        uploader = Mock()
        uploader.upload.return_value = {"success": True, "provider": "SIMULADO"}
        self.replace(controller, "CloudUploader", Mock(return_value=uploader))
        started = perf_counter()
        result = controller._sync_offline_backlog()
        self.assertEqual(result["documents"], 100)
        self.assertEqual(uploader.upload.call_count, 100)
        self.assertEqual(len(self.db.get_queue_items(status="UPLOADED")), 100)
        self.assertLess(perf_counter() - started, 15)
