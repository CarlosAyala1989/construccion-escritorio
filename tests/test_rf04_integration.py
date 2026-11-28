from pathlib import Path
from rf_test_support import RFTestCase
from src.core.secure_file_writer import SECURE_FILE_MAGIC


class RF04IntegrationTests(RFTestCase):
    def test_scanner_importa_solo_bytes_cifrados_en_directorio_de_sesion(self):
        source = self.pdf()
        self.scanner._begin_secure_capture_storage()
        imported = self.scanner.import_files([source])
        self.assertEqual(len(imported), 1)
        stored = Path(imported[0]).read_bytes()
        self.assertTrue(stored.startswith(SECURE_FILE_MAGIC))
        self.assertNotIn(b"%PDF", stored)
        self.assertEqual(self.writer.read_secure(imported[0]), Path(source).read_bytes())
        self.assertEqual(Path(imported[0]).parent, Path(self.scanner.temp_folder))
