from rf_test_support import RFTestCase, WORKSPACE, PdfReader, controller


class RF09FunctionalTests(RFTestCase):
    def test_pipeline_sin_politicas_genera_pdf_con_clave_base(self):
        self.pipeline(text="documento publico")
        result = controller._process_single_document(self.pdf(), WORKSPACE["id"])
        self.assertTrue(result["success"])
        self.assertEqual(result["encryption"]["type"], "DEFAULT")
        reader = PdfReader(result["output_path"])
        self.assertTrue(reader.is_encrypted)
        self.assertNotEqual(reader.decrypt(WORKSPACE["defaultPassword"]), 0)
