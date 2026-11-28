from pathlib import Path
from rf_test_support import RFTestCase, scanner_module


class RF05FunctionalTests(RFTestCase):
    def test_detecta_durante_atasco_y_recupera_cola_al_reanudar(self):
        self.scanner._begin_secure_capture_storage()
        watched = Path(scanner_module.WATCH_DIR) / "folio.pdf"
        watched.write_bytes(b"folio escaneado")
        self.scanner.pause_capture("atasco")
        self.scanner._on_new_file(str(watched))
        self.assertEqual(self.scanner.memory_queue, [str(watched)])
        self.assertTrue(watched.exists())
        result = self.scanner.resume_capture()
        self.assertEqual(result["processed"], 1)
        self.assertFalse(result["paused"])
        self.assertEqual(result["queued"], 0)
        self.assertFalse(watched.exists())
        stored = Path(self.scanner.temp_folder) / "folio.pdf"
        self.assertEqual(self.writer.read_secure(str(stored)), b"folio escaneado")
