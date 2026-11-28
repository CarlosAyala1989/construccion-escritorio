from rf_test_support import RFTestCase


class RF04FunctionalTests(RFTestCase):
    def test_recupera_folio_tras_reinicio_sin_guardar_clave_de_sesion(self):
        destination = str(self.root / "folio.pdf")
        self.writer.write_secure_bytes(b"documento privado", destination)
        self.writer.deactivate_session()
        self.writer._session_keys.clear()
        self.assertEqual(self.writer.read_secure(destination), b"documento privado")
        self.assertEqual([item.name for item in self.root.glob("*.key")], [])
