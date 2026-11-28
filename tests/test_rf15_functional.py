from unittest.mock import Mock
from rf_test_support import RFTestCase, WORKSPACE, PdfReader, controller


class RF15FunctionalTests(RFTestCase):
    def test_compresion_habilitada_ocurre_antes_del_cifrado_obligatorio(self):
        self.pipeline(text="documento grande")
        self.db._set_cached("config", '{"compressionEnabled":true,"compressionThresholdMb":0}')
        events = []
        original_compress = controller.CloudUploader.compress_pdf
        original_encrypt = controller.crypto.encrypt_pdf

        def compress(uploader, source, destination):
            self.assertFalse(PdfReader(source).is_encrypted)
            events.append("comprimir")
            return original_compress(uploader, source, destination)

        def encrypt(source, destination, password):
            events.append("cifrar")
            return original_encrypt(source, destination, password)

        self.replace(controller.CloudUploader, "compress_pdf", compress)
        self.replace(controller.crypto, "encrypt_pdf", Mock(side_effect=encrypt))
        result = controller._process_single_document(self.pdf(), WORKSPACE["id"])
        self.assertTrue(result["success"])
        self.assertTrue(result["compressed"])
        self.assertEqual(events, ["comprimir", "cifrar"])
        self.assertTrue(PdfReader(result["output_path"]).is_encrypted)
