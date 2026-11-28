from pathlib import Path
from unittest.mock import Mock
from rf_test_support import RFTestCase, scanner_module


class RF05IntegrationTests(RFTestCase):
    def test_fallo_fisico_pausa_y_no_borra_folios_cifrados(self):
        self.scanner._begin_secure_capture_storage()
        existing = self.scanner.import_files([self.pdf()])[0]
        before = Path(existing).read_bytes()
        self.replace(scanner_module.sys, "platform", "linux")
        run = self.replace(scanner_module.subprocess, "run", Mock(return_value=Mock(
            returncode=1, stdout=b"", stderr=b"paper jam")))
        self.replace(scanner_module.time, "sleep", Mock())
        with self.assertLogs("src.hardware.scanner", level="WARNING"):
            result = self.scanner.scan_physical_document("scanner-sintetico")
        self.assertIsNone(result)
        self.assertTrue(self.scanner.is_paused)
        self.assertEqual(run.call_count, 2)
        self.assertEqual(Path(existing).read_bytes(), before)
