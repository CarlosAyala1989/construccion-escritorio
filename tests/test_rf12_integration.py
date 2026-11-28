from rf_test_support import RFTestCase
from src.database.sqlite_manager import DatabaseManager


class RF12IntegrationTests(RFTestCase):
    def test_cola_sqlite_sobrevive_reapertura_con_ruta_protegida(self):
        protected = self.protected_pdf()
        identifier = self.db.add_to_queue(protected, "acta.pdf", "espacio-1", "Obras 2026")
        self.db.update_queue_item(identifier, status="PROCESSED", encryption_type="DEFAULT")
        reopened = DatabaseManager()
        item = reopened.get_queue_item(identifier)
        self.assertEqual(item["file_path"], protected)
        self.assertEqual(item["status"], "PROCESSED")
        self.assertEqual(item["encryption_type"], "DEFAULT")
        self.assertIsNone(item["encryption_password"])
