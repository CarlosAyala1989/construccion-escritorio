from unittest.mock import Mock
from rf_test_support import RFTestCase, controller


class RF11AcceptanceTests(RFTestCase):
    def test_cuenta_sin_permiso_no_corrige_ni_envia(self):
        self.pipeline()
        identifier, original = self.pending_correction()
        self.replace(self.db, "get_user_workspaces", Mock(return_value=[]))
        result = controller.correct_document(identifier, "acta.pdf")
        self.assertFalse(result["success"])
        self.assertIn("acceso", result["error"])
        controller.ocr.extract_text_from_pdf.assert_not_called()
        controller.vision.check_document.assert_not_called()
        self.assertEqual(self.db.get_queue_item(identifier)["file_path"], original)
        self.assertEqual(self.db.get_queue_item(identifier)["status"], "PENDING_REVIEW")
