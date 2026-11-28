from rf_test_support import RFTestCase, WORKSPACE, SEMANTIC, VISUAL
from src.core.crypto_engine import CryptoEngine


class RF10AcceptanceTests(RFTestCase):
    def test_fallback_visual_sin_clave_y_ausencia_de_reglas(self):
        engine = CryptoEngine()
        result = engine.resolve_password(WORKSPACE, SEMANTIC, {**VISUAL, "password": ""})
        self.assertEqual(result["type"], "SEMANTIC")
        self.assertEqual(result["password"], SEMANTIC["password"])
        self.assertEqual(engine.resolve_password(WORKSPACE, None, None)["type"], "DEFAULT")
