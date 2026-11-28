from rf_test_support import RFTestCase


class RF05UnitTests(RFTestCase):
    def test_pausa_informa_causa_y_conserva_cola(self):
        self.scanner.memory_queue = ["folio-1.pdf"]
        result = self.scanner.pause_capture("Atasco del alimentador")
        self.assertTrue(result["paused"])
        self.assertEqual(result["queued"], 1)
        self.assertEqual(self.scanner.memory_queue, ["folio-1.pdf"])
        self.assertIn("Atasco", self.scanner.pause_reason)
