import base64
from rf_test_support import RFTestCase
from src.core.local_crypto import (
    encrypt_local_payload, decrypt_local_payload, ENCRYPTED_PAYLOAD_PREFIX, LocalCryptoError)


class RF16AcceptanceTests(RFTestCase):
    def test_rechaza_cambio_de_bytes_en_bitacora(self):
        encrypted = encrypt_local_payload({"action": "CAPTURA"})
        packed = bytearray(base64.urlsafe_b64decode(encrypted[len(ENCRYPTED_PAYLOAD_PREFIX):]))
        packed[-1] ^= 1
        altered = ENCRYPTED_PAYLOAD_PREFIX + base64.urlsafe_b64encode(packed).decode()
        with self.assertRaises(LocalCryptoError):
            decrypt_local_payload(altered)
