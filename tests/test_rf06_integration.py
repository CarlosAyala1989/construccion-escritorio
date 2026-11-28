from unittest.mock import Mock
from rf_test_support import RFTestCase
from src.core.ocr_engine import OCREngine


class RF06IntegrationTests(RFTestCase):
    def test_pdf_escaneado_entrega_ocr_a_extractor_de_metadatos(self):
        engine = OCREngine()
        recognition = self.replace(engine, "_ocr_from_pdf", Mock(return_value="Folio: 0042"))
        source = self.pdf()
        text = engine.extract_text_from_pdf(source)
        recognition.assert_called_once_with(source)
        self.assertEqual(engine.last_text, "Folio: 0042")
        self.assertEqual(engine.extract_nomenclature(text, [{"fieldName": "Folio"}]), {"Folio": "0042"})
