from pathlib import Path
from unittest.mock import Mock
from rf_test_support import RFTestCase


class RF05AcceptanceTests(RFTestCase):
    def test_segundo_fallo_conserva_archivo_actual_y_resto_del_lote(self):
        self.scanner._begin_secure_capture_storage()
        sources = [self.pdf(f"entrada-{index}.pdf") for index in range(3)]
        self.scanner.pause_capture("atasco")
        for source in sources:
            self.scanner._on_new_file(source)
        original = self.scanner._secure_source_file
        failing = self.replace(self.scanner, "_secure_source_file", Mock(side_effect=OSError("atasco")))
        with self.assertLogs("src.hardware.scanner", level="WARNING"):
            result = self.scanner.resume_capture()
        self.assertTrue(result["paused"])
        self.assertEqual(self.scanner.memory_queue, sources)
        self.assertTrue(all(Path(source).exists() for source in sources))
        failing.side_effect = original
        recovered = self.scanner.resume_capture()
        self.assertEqual(recovered["processed"], 3)
        self.assertEqual(self.scanner.memory_queue, [])
