from pathlib import Path
from unittest.mock import Mock
from rf_test_support import RFTestCase, controller


class RF11FunctionalTests(RFTestCase):
    def test_fallo_de_revaluacion_mantiene_pendiente_y_original_cifrado(self):
        self.pipeline()
        identifier, original = self.pending_correction()
        before = Path(original).read_bytes()
        self.replace(controller.vision, "check_document", Mock(side_effect=RuntimeError("IA no disponible")))
        with self.assertLogs("src.controller", level="ERROR"):
            result = controller.correct_document(identifier, "corregido.pdf")
        self.assertFalse(result["success"])
        self.assertEqual(self.db.get_queue_item(identifier)["status"], "PENDING_REVIEW")
        self.assertEqual(Path(original).read_bytes(), before)
        self.assertEqual(list(Path(controller.OUTPUT_DIR).glob("*.pdf")), [])
        self.assertFalse(controller._sync_wakeup_event.is_set())
