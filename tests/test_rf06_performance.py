from time import perf_counter
from rf_test_support import RFTestCase
from src.core.ocr_engine import OCREngine


class RF06PerformanceTests(RFTestCase):
    def test_extrae_mil_grupos_de_metadatos_sin_truncar_folios(self):
        engine = OCREngine()
        started = perf_counter()
        for index in range(1000):
            self.assertEqual(engine.extract_nomenclature(f"Folio: {index:04d}",
                             [{"fieldName": "Folio"}]), {"Folio": f"{index:04d}"})
        self.assertLess(perf_counter() - started, 5)
