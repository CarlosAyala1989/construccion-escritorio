from time import perf_counter
from rf_test_support import RFTestCase


class RF04PerformanceTests(RFTestCase):
    def test_cifra_y_autentica_cien_folios_sinteticos(self):
        started = perf_counter()
        for index in range(100):
            content = (f"folio-{index}:".encode()) * 1024
            destination = str(self.root / f"{index}.pdf")
            self.writer.write_secure_bytes(content, destination)
            self.assertEqual(self.writer.read_secure(destination), content)
        self.assertLess(perf_counter() - started, 10)
