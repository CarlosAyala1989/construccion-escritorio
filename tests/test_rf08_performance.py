import os
import tempfile
import time
import unittest

from src.core.pending_tray import PendingTray


class PendingTrayPerformanceTests(unittest.TestCase):
    def test_deriva_ciento_veinte_colisiones_sin_perder_archivos(self):
        item_count = 120
        with tempfile.TemporaryDirectory() as temp_dir:
            pending_dir = os.path.join(temp_dir, "pendientes")
            source_dir = os.path.join(temp_dir, "origenes")
            destinations = []
            started_at = time.perf_counter()

            for index in range(item_count):
                item_dir = os.path.join(source_dir, str(index))
                os.makedirs(item_dir)
                source_path = os.path.join(item_dir, "folio.pdf")
                with open(source_path, "wb") as source_file:
                    source_file.write(str(index).encode("utf-8"))
                destinations.append(PendingTray.HandleOCRFailure(source_path, pending_dir))

            elapsed_seconds = time.perf_counter() - started_at

            self.assertEqual(len(set(destinations)), item_count)
            self.assertTrue(all(os.path.isfile(destination) for destination in destinations))
            self.assertLess(elapsed_seconds, 10)
