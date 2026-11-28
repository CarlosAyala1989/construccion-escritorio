import os
import tempfile
import unittest

from src.core.pending_tray import PendingTray


class PendingTrayFunctionalTests(unittest.TestCase):
    def test_crea_la_bandeja_y_devuelve_la_ruta_resultante(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source_path = os.path.join(temp_dir, "entrada", "lectura-incompleta.pdf")
            pending_dir = os.path.join(temp_dir, "revision", "pendientes")
            os.makedirs(os.path.dirname(source_path))
            with open(source_path, "wb") as source_file:
                source_file.write(b"folio para revision")

            destination = PendingTray.HandleOCRFailure(source_path, pending_dir)

            self.assertEqual(os.path.basename(destination), "lectura-incompleta.pdf")
            self.assertTrue(os.path.isfile(destination))
            self.assertFalse(os.path.exists(source_path))
