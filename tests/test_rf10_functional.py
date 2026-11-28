from rf_test_support import RFTestCase, WORKSPACE, SEMANTIC, VISUAL, PdfReader, controller


class RF10FunctionalTests(RFTestCase):
    def test_conflicto_cifra_solo_con_regla_visual(self):
        self.pipeline(policies=[SEMANTIC, VISUAL], visual=VISUAL)
        result = controller._process_single_document(self.pdf(), WORKSPACE["id"])
        self.assertTrue(result["success"])
        self.assertEqual(result["encryption"]["policy_id"], VISUAL["id"])
        reader = PdfReader(result["output_path"])
        self.assertEqual(reader.decrypt(SEMANTIC["password"]), 0)
        self.assertNotEqual(reader.decrypt(VISUAL["password"]), 0)
