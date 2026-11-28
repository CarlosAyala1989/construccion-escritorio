from time import perf_counter
from rf_test_support import RFTestCase, WORKSPACE, SEMANTIC, VISUAL
from src.core.crypto_engine import CryptoEngine


class RF10PerformanceTests(RFTestCase):
    def test_resuelve_diez_mil_conflictos_con_prioridad_visual(self):
        engine = CryptoEngine()
        started = perf_counter()
        for _ in range(10000):
            self.assertEqual(engine.resolve_password(WORKSPACE, SEMANTIC, VISUAL)["policy_id"], VISUAL["id"])
        self.assertLess(perf_counter() - started, 5)
