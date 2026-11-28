from pathlib import Path
from unittest.mock import Mock
from rf_test_support import RFTestCase, WORKSPACE, controller


class RF06AcceptanceTests(RFTestCase):
    def test_lectura_incompleta_solicita_revision_y_conserva_original(self):
        self.pipeline(text="documento sin folio")
        self.replace(self.db, "get_nomenclatures", Mock(return_value=[{"fieldName": "Folio"}]))
        source = self.pdf()
        original = Path(source).read_bytes()
        result = controller._process_single_document(source, WORKSPACE["id"])
        self.assertFalse(result["success"])
        self.assertTrue(result["needs_review"])
        self.assertEqual(Path(source).read_bytes(), original)
        self.assertEqual(list(Path(controller.OUTPUT_DIR).rglob("*.pdf")), [])
