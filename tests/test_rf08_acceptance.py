import os
import tempfile
import unittest

from src.core.pending_tray import PendingTray


class PendingTrayAcceptanceTests(unittest.TestCase):
    def test_conserva_el_archivo_existente_y_deriva_a_v2(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            pending_dir = os.path.join(temp_dir, "pendientes")
            os.makedirs(pending_dir)
            existing_path = os.path.join(pending_dir, "folio.pdf")
            with open(existing_path, "wb") as existing_file:
                existing_file.write(b"version anterior")

            source_path = os.path.join(temp_dir, "entrada", "folio.pdf")
            os.makedirs(os.path.dirname(source_path))
            with open(source_path, "wb") as source_file:
                source_file.write(b"nueva version")

            destination = PendingTray.HandleOCRFailure(source_path, pending_dir)

            self.assertEqual(destination, os.path.join(pending_dir, "folio_v2.pdf"))
            with open(existing_path, "rb") as existing_file:
                self.assertEqual(existing_file.read(), b"version anterior")
            with open(destination, "rb") as pending_file:
                self.assertEqual(pending_file.read(), b"nueva version")
