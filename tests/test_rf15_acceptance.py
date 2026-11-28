from unittest.mock import Mock
from rf_test_support import RFTestCase, WORKSPACE, PdfReader, controller


class RF15AcceptanceTests(RFTestCase):
    def test_compresion_desactivada_o_fallida_mantiene_cifrado(self):
        self.pipeline(text="documento")
        compressor = self.replace(controller.CloudUploader, "compress_pdf", Mock(return_value=False))
        result = controller._process_single_document(self.pdf(), WORKSPACE["id"])
        self.assertTrue(result["success"])
        self.assertFalse(result["compressed"])
        compressor.assert_not_called()
        self.db._set_cached("config", '{"compressionEnabled":true,"compressionThresholdMb":0}')
        result = controller._process_single_document(self.pdf(), WORKSPACE["id"])
        compressor.assert_called_once()
        self.assertTrue(result["success"])
        self.assertFalse(result["compressed"])
        reader = PdfReader(result["output_path"])
        self.assertNotEqual(reader.decrypt(WORKSPACE["defaultPassword"]), 0)
