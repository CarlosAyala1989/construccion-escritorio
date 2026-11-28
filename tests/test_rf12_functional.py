from pathlib import Path
from unittest.mock import Mock
from rf_test_support import RFTestCase, WORKSPACE, PdfReader, controller


class RF12FunctionalTests(RFTestCase):
    def test_sin_red_procesa_y_conserva_pdf_protegido_para_reintento(self):
        self.pipeline(text="documento offline")
        identifier, _ = self.pending_correction()
        self.db.update_queue_item(identifier, status="PENDING")
        uploader = Mock()
        uploader.upload.return_value = {"success": False, "error": "Sin conexión", "provider": "NONE"}
        self.replace(controller, "CloudUploader", Mock(return_value=uploader))
        # La compresión está desactivada y no necesita métodos del cargador.
        result = controller._process_all_pending()
        self.assertEqual(result, {"processed": 1, "errors": 0, "uploaded": 0})
        item = self.db.get_queue_item(identifier)
        self.assertEqual(item["status"], "PROCESSED")
        self.assertTrue(Path(item["file_path"]).exists())
        reader = PdfReader(item["file_path"])
        self.assertTrue(reader.is_encrypted)
        self.assertNotEqual(reader.decrypt(WORKSPACE["defaultPassword"]), 0)
