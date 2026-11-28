import os
import tempfile
import unittest

from src.core.file_structurer import FileStructurer


class FileStructurerFunctionalTests(unittest.TestCase):
    def test_construye_nombre_y_carpetas_desde_metadatos(self):
        with tempfile.TemporaryDirectory() as output_dir:
            result = FileStructurer.RenameAndStructure(
                {"entidad": "Gobernanza", "area": "Obras", "folio": "A-12"},
                output_dir,
                separator="-",
            )

            self.assertEqual(
                result,
                os.path.join(
                    output_dir,
                    "Gobernanza",
                    "Obras",
                    "Gobernanza-Obras-A-12.pdf",
                ),
            )
