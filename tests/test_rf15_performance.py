from time import perf_counter
from rf_test_support import RFTestCase, PdfReader
from src.sync.cloud_uploader import CloudUploader


class RF15PerformanceTests(RFTestCase):
    def test_reescribe_veinticinco_pdfs_multipagina(self):
        source, uploader = self.pdf(pages=3), CloudUploader()
        started = perf_counter()
        for index in range(25):
            destination = str(self.root / f"comprimido-{index}.pdf")
            self.assertTrue(uploader.compress_pdf(source, destination))
            self.assertEqual(len(PdfReader(destination).pages), 3)
        self.assertLess(perf_counter() - started, 10)
