from pathlib import Path
from time import perf_counter
from rf_test_support import RFTestCase, scanner_module


class RF05PerformanceTests(RFTestCase):
    def test_recupera_cien_folios_pausados_sin_perdidas(self):
        self.scanner._begin_secure_capture_storage()
        self.scanner.pause_capture("atasco")
        started = perf_counter()
        for index in range(100):
            source = Path(scanner_module.WATCH_DIR) / f"{index}.pdf"
            source.write_bytes(f"folio-{index}".encode())
            self.scanner._on_new_file(str(source))
        result = self.scanner.resume_capture()
        self.assertEqual(result["processed"], 100)
        for index in range(100):
            stored = str(Path(self.scanner.temp_folder) / f"{index}.pdf")
            self.assertEqual(self.writer.read_secure(stored), f"folio-{index}".encode())
        self.assertLess(perf_counter() - started, 10)
