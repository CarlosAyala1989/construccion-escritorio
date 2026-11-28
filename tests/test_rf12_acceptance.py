from pathlib import Path
from unittest.mock import Mock
from rf_test_support import RFTestCase, controller


class RF12AcceptanceTests(RFTestCase):
    def test_subida_fallida_conserva_copia_aunque_borrado_este_habilitado(self):
        protected = self.protected_pdf()
        identifier = self.db.add_to_queue(protected, "acta.pdf", "espacio-1", "Obras")
        self.db.update_queue_item(identifier, status="PROCESSED", encryption_type="DEFAULT")
        before = Path(protected).read_bytes()
        uploader = Mock()
        uploader.upload.return_value = {"success": False, "error": "Sin Internet"}
        result = controller._upload_processed_item(
            self.db.get_queue_item(identifier), uploader, {"deleteLocalAfterUpload": True})
        self.assertFalse(result["success"])
        self.assertEqual(self.db.get_queue_item(identifier)["status"], "PROCESSED")
        self.assertEqual(Path(protected).read_bytes(), before)
        self.assertEqual(self.db.get_queue_item(identifier)["error_message"], "Sin Internet")
