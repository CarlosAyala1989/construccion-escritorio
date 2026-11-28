import os
import tempfile
import unittest

from src.core.pending_tray import PendingTray


class PendingTrayUnitTests(unittest.TestCase):
    def test_registra_y_devuelve_fallo_si_no_existe_el_origen(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            missing_source = os.path.join(temp_dir, "no-existe.pdf")
            pending_dir = os.path.join(temp_dir, "pendientes")

            with self.assertLogs("src.core.pending_tray", level="ERROR"):
                result = PendingTray.HandleOCRFailure(missing_source, pending_dir)

            self.assertIsNone(result)
            self.assertTrue(os.path.isdir(pending_dir))
