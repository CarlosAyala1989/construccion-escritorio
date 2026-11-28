from rf_test_support import RFTestCase
from src.core.local_crypto import encrypt_local_payload, decrypt_local_payload, LocalCryptoError


class RF16UnitTests(RFTestCase):
    def test_cifrado_autenticado_reversible_y_rechazo_de_texto_claro(self):
        payload = {"action": "CAPTURA", "details": "folio confidencial", "usuario": "José"}
        encrypted = encrypt_local_payload(payload)
        self.assertNotIn("confidencial", encrypted)
        self.assertEqual(decrypt_local_payload(encrypted), payload)
        with self.assertRaises(LocalCryptoError):
            decrypt_local_payload('{"action":"CAPTURA"}')
