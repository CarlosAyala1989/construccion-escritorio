from rf_test_support import RFTestCase
from src.sync.cloud_uploader import CloudUploader, BYTES_PER_MEGABYTE


class RF15UnitTests(RFTestCase):
    def test_comprime_solo_si_supera_umbral_estricto(self):
        source = self.root / "grande.pdf"
        source.write_bytes(b"x" * BYTES_PER_MEGABYTE)
        uploader = CloudUploader()
        self.assertFalse(uploader.should_compress(str(source), 1))
        self.assertTrue(uploader.should_compress(str(source), 0.5))
