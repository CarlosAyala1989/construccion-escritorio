from pathlib import Path
from unittest.mock import Mock
from rf_test_support import RFTestCase, WORKSPACE, controller


class RF06FunctionalTests(RFTestCase):
    def test_metadatos_ocr_determinan_ruta_del_pdf_protegido(self):
        self.pipeline(text="Anio: 2026\nFolio: 0042")
        self.replace(self.db, "get_nomenclatures", Mock(return_value=[
            {"fieldName": "Anio"}, {"fieldName": "Folio"}]))
        result = controller._process_single_document(self.pdf(), WORKSPACE["id"])
        self.assertTrue(result["success"])
        self.assertEqual(Path(result["output_path"]).relative_to(controller.OUTPUT_DIR).as_posix(),
                         "2026/2026_0042.pdf")
