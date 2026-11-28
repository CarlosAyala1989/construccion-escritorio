from rf_test_support import RFTestCase, WORKSPACE, PdfReader
from src.core.crypto_engine import CryptoEngine


class RF09IntegrationTests(RFTestCase):
    def test_protege_pdf_real_con_clave_del_espacio(self):
        result = CryptoEngine().process_document(self.pdf(), WORKSPACE, None, None, str(self.root / "processed_dir"))
        self.assertTrue(result["success"])
        reader = PdfReader(result["output_path"])
        self.assertTrue(reader.is_encrypted)
        self.assertEqual(reader.decrypt("clave-incorrecta"), 0)
        self.assertNotEqual(reader.decrypt(WORKSPACE["defaultPassword"]), 0)
        self.assertEqual(len(reader.pages), 1)
