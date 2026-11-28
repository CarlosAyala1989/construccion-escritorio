from time import perf_counter
from rf_test_support import RFTestCase


class RF12PerformanceTests(RFTestCase):
    def test_persiste_doscientos_documentos_offline_con_identidad_estable(self):
        protected = self.protected_pdf()
        started = perf_counter()
        identifiers = []
        for index in range(200):
            identifier = self.db.add_to_queue(protected, f"folio-{index}.pdf", "espacio-1", "Obras")
            self.db.update_queue_item(identifier, status="PROCESSED", encryption_type="DEFAULT")
            identifiers.append(identifier)
        items = self.db.get_queue_items(status="PROCESSED")
        self.assertEqual({item["id"] for item in items}, set(identifiers))
        self.assertTrue(all(item["file_path"] == protected for item in items))
        self.assertLess(perf_counter() - started, 15)
