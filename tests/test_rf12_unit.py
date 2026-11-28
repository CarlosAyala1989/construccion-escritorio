from unittest.mock import Mock
from rf_test_support import RFTestCase, controller


class RF12UnitTests(RFTestCase):
    def test_no_envia_un_elemento_sin_estado_procesado(self):
        uploader = Mock()
        result = controller._upload_processed_item({"id": "doc", "status": "PENDING"}, uploader, {})
        self.assertFalse(result["success"])
        uploader.upload.assert_not_called()
