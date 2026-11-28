import os
import tempfile
import unittest

from src.core.file_structurer import FileStructurer


class FileStructurerAcceptanceTests(unittest.TestCase):
    def test_impide_que_metadatos_salgan_de_la_carpeta_base(self):
        with tempfile.TemporaryDirectory() as output_dir:
            result = FileStructurer.RenameAndStructure(
                {"area": "../externo", "folio": "0001"},
                output_dir,
            )

            self.assertIsNotNone(result)
            self.assertEqual(os.path.commonpath([output_dir, result]), output_dir)
            self.assertEqual(os.path.basename(result), "externo_0001.pdf")
