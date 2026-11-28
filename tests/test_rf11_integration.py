from pathlib import Path
from rf_test_support import RFTestCase, SEMANTIC, VISUAL, PdfReader, controller


class RF11IntegrationTests(RFTestCase):
    def test_correccion_relee_cifrado_y_ejecuta_ocr_vision_y_seguridad(self):
        self.pipeline(policies=[SEMANTIC, VISUAL], visual=VISUAL)
        identifier, original = self.pending_correction()
        result = controller.correct_document(identifier, "corregido")
        self.assertTrue(result["success"])
        controller.ocr.extract_text_from_pdf.assert_called_once()
        controller.vision.check_document.assert_called_once()
        item = self.db.get_queue_item(identifier)
        self.assertEqual(item["status"], "PROCESSED")
        self.assertEqual(item["policy_id"], VISUAL["id"])
        reader = PdfReader(item["file_path"])
        self.assertNotEqual(reader.decrypt(VISUAL["password"]), 0)
        self.assertFalse(Path(original).exists())
