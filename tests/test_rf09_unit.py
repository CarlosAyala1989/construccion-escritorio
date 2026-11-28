from rf_test_support import RFTestCase, WORKSPACE
from src.core.crypto_engine import CryptoEngine


class RF09UnitTests(RFTestCase):
    def test_sin_reglas_aplica_base_y_rechaza_ausencia_de_clave(self):
        engine = CryptoEngine()
        resolution = engine.resolve_password(WORKSPACE, None, None)
        self.assertEqual(resolution["password"], WORKSPACE["defaultPassword"])
        self.assertEqual(resolution["type"], "DEFAULT")
        self.assertIsNone(resolution["policy_id"])
        self.assertEqual(engine.resolve_password({}, None, None)["type"], "NONE")
