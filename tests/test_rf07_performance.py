import tempfile
import time
import unittest

from src.core.file_structurer import FileStructurer


class FileStructurerPerformanceTests(unittest.TestCase):
    def test_estructura_doscientos_cincuenta_folios(self):
        folio_count = 250
        with tempfile.TemporaryDirectory() as output_dir:
            started_at = time.perf_counter()

            results = [
                FileStructurer.RenameAndStructure(
                    {"lote": "2026", "expediente": f"E{folio}", "documento": f"F{folio}"},
                    output_dir,
                )
                for folio in range(folio_count)
            ]

            elapsed_seconds = time.perf_counter() - started_at

            self.assertEqual(len(results), folio_count)
            self.assertEqual(len(set(results)), folio_count)
            self.assertLess(elapsed_seconds, 10)
