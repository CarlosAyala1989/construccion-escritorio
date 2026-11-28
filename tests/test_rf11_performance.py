from time import perf_counter
from rf_test_support import RFTestCase, controller


class RF11PerformanceTests(RFTestCase):
    def test_revalua_veinte_correcciones_sin_omitir_ia(self):
        self.pipeline(text="documento corregido")
        started = perf_counter()
        for index in range(20):
            identifier, _ = self.pending_correction()
            result = controller.correct_document(identifier, f"corregido-{index}.pdf")
            self.assertTrue(result["success"])
            self.assertEqual(self.db.get_queue_item(identifier)["status"], "PROCESSED")
        self.assertEqual(controller.ocr.extract_text_from_pdf.call_count, 20)
        self.assertEqual(controller.vision.check_document.call_count, 20)
        self.assertLess(perf_counter() - started, 15)
