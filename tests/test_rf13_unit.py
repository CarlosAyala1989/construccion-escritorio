from unittest.mock import Mock
from rf_test_support import RFTestCase, controller


class RF13UnitTests(RFTestCase):
    def test_sin_conexion_no_inicia_transferencias(self):
        factory = self.replace(controller, "CloudUploader", Mock())
        self.assertEqual(controller._sync_offline_backlog(), {"documents": 0, "logs": 0})
        factory.assert_not_called()
