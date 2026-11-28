from rf_test_support import RFTestCase
from src.core.secure_file_writer import SecureSessionError


class RF04UnitTests(RFTestCase):
    def test_rechaza_escritura_sin_sesion_y_no_crea_archivo(self):
        self.writer.deactivate_session()
        destination = self.root / "sin-sesion.pdf"
        with self.assertRaises(SecureSessionError):
            self.writer.write_secure_bytes(b"folio sensible", str(destination))
        self.assertFalse(destination.exists())
