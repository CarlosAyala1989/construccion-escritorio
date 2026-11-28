from pathlib import Path
from rf_test_support import RFTestCase


class RF04AcceptanceTests(RFTestCase):
    def test_rechaza_folio_manipulado_sin_devolver_contenido(self):
        destination = self.root / "folio.pdf"
        self.writer.write_secure_bytes(b"contenido confidencial", str(destination))
        payload = bytearray(destination.read_bytes())
        payload[-1] ^= 1
        destination.write_bytes(payload)
        with self.assertRaises(ValueError):
            self.writer.read_secure(str(destination))

    def test_sesiones_distintas_producen_cifrados_distintos(self):
        first, second = self.root / "uno.pdf", self.root / "dos.pdf"
        self.writer.write_secure_bytes(b"mismo folio", str(first))
        self.writer.begin_session("otra-sesion")
        self.writer.write_secure_bytes(b"mismo folio", str(second))
        self.assertNotEqual(Path(first).read_bytes(), Path(second).read_bytes())
        self.assertEqual(self.writer.read_secure(str(first)), self.writer.read_secure(str(second)))
