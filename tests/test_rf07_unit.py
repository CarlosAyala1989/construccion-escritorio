import unittest

from src.core.file_structurer import FileStructurer


class FileStructurerUnitTests(unittest.TestCase):
    def test_limpia_caracteres_invalidos_y_valores_vacios(self):
        self.assertEqual(FileStructurer._clean_path_value("../Plan:<2026>"), "Plan2026")
        self.assertIsNone(FileStructurer._clean_path_value("... "))
