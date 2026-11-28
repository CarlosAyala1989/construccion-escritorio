from rf_test_support import RFTestCase, controller


class RF11UnitTests(RFTestCase):
    def test_nombre_corregido_no_puede_escapar_de_salida(self):
        for value in ("", "../fuera.pdf", "carpeta/acta.pdf", "acta?.pdf", ".."):
            with self.subTest(value=value):
                self.assertIsNone(controller._normalize_corrected_pdf_name(value))
        self.assertEqual(controller._normalize_corrected_pdf_name(" acta "), "acta.pdf")
