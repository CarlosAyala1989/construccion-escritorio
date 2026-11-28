import os
import tempfile
import unittest

from src.core.file_structurer import FileStructurer


class FileStructurerIntegrationTests(unittest.TestCase):
    def test_crea_la_jerarquia_y_no_escribe_el_pdf(self):
        with tempfile.TemporaryDirectory() as output_dir:
            result = FileStructurer.RenameAndStructure(
                {"anio": "2026", "tipo": "Contrato", "folio": "001"},
                output_dir,
            )

            expected_path = os.path.join(
                output_dir,
                "2026",
                "Contrato",
                "2026_Contrato_001.pdf",
            )
            self.assertEqual(result, expected_path)
            self.assertTrue(os.path.isdir(os.path.dirname(expected_path)))
            self.assertFalse(os.path.exists(expected_path))
