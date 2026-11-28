from rf_test_support import RFTestCase, WORKSPACE, SEMANTIC, VISUAL
from src.core.crypto_engine import CryptoEngine


class RF10UnitTests(RFTestCase):
    def test_visual_supera_semantica_aunque_tenga_menor_prioridad_numerica(self):
        result = CryptoEngine().resolve_password(WORKSPACE, SEMANTIC, VISUAL)
        self.assertEqual(result["type"], "VISUAL")
        self.assertEqual(result["policy_id"], VISUAL["id"])
        self.assertEqual(result["password"], VISUAL["password"])
