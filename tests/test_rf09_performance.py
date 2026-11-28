from time import perf_counter
from rf_test_support import RFTestCase, WORKSPACE, PdfReader
from src.core.crypto_engine import CryptoEngine


class RF09PerformanceTests(RFTestCase):
    def test_cifra_veinticinco_pdfs_con_clave_base(self):
        engine, source = CryptoEngine(), self.pdf()
        started = perf_counter()
        for index in range(25):
            destination = str(self.root / f"protegido-{index}.pdf")
            self.assertTrue(engine.encrypt_pdf(source, destination, WORKSPACE["defaultPassword"]))
            reader = PdfReader(destination)
            self.assertNotEqual(reader.decrypt(WORKSPACE["defaultPassword"]), 0)
            self.assertEqual(len(reader.pages), 1)
        self.assertLess(perf_counter() - started, 15)
