import os
import tempfile
import unittest

from src.core.pending_tray import PendingTray


class PendingTrayIntegrationTests(unittest.TestCase):
    def test_mueve_el_archivo_y_conserva_su_contenido(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            source_path = os.path.join(temp_dir, "origen", "folio.pdf")
            pending_dir = os.path.join(temp_dir, "pendientes")
            os.makedirs(os.path.dirname(source_path))
            with open(source_path, "wb") as source_file:
                source_file.write(b"contenido protegido")

            destination = PendingTray.HandleOCRFailure(source_path, pending_dir)

            self.assertEqual(destination, os.path.join(pending_dir, "folio.pdf"))
            self.assertFalse(os.path.exists(source_path))
            with open(destination, "rb") as pending_file:
                self.assertEqual(pending_file.read(), b"contenido protegido")
