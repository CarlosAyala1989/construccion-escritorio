import json
from pathlib import Path
from rf_test_support import RFTestCase, WORKSPACE, controller


class RF09AcceptanceTests(RFTestCase):
    def test_sin_clave_no_produce_documento_para_envio(self):
        self.pipeline(text="documento")
        self.workspace["defaultPassword"] = ""
        self.db._set_cached("workspaces", json.dumps([self.workspace]))
        result = controller._process_single_document(self.pdf(), WORKSPACE["id"])
        self.assertFalse(result["success"])
        self.assertTrue(result["needs_review"])
        self.assertEqual(list(Path(controller.OUTPUT_DIR).rglob("*.pdf")), [])
