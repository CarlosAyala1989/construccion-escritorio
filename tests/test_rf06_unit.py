from rf_test_support import RFTestCase
from src.core.ocr_engine import OCREngine


class RF06UnitTests(RFTestCase):
    def test_extrae_requeridos_y_omite_opcionales_ausentes(self):
        engine = OCREngine()
        fields = [{"fieldName": "Folio"}, {"fieldName": "Area"},
                  {"fieldName": "Fecha", "isRequired": False}]
        self.assertEqual(engine.extract_nomenclature("Folio: A-12\nArea: Obras", fields),
                         {"Folio": "A-12", "Area": "OBRAS"})
        self.assertIsNone(engine.extract_nomenclature("Folio: A-12", fields))
        self.assertIsNone(engine.extract_nomenclature("", fields))
