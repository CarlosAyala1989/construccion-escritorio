import json
from pathlib import Path
from unittest.mock import Mock
from rf_test_support import RFTestCase, controller


class RF13IntegrationTests(RFTestCase):
    def test_reconexion_copia_pdf_y_confirma_cola_con_cargador_real(self):
        protected = self.protected_pdf()
        destination = self.root / "repositorio"
        self.workspace["cloudPath"] = f"LOCAL:{destination}"
        self.db._set_cached("workspaces", json.dumps([self.workspace]))
        identifier = self.db.add_to_queue(protected, "acta.pdf", "espacio-1", "Obras")
        self.db.update_queue_item(identifier, status="PROCESSED")
        self.replace(self.db, "is_online", Mock(return_value=True))
        result = controller._sync_offline_backlog()
        self.assertEqual(result["documents"], 1)
        self.assertEqual(self.db.get_queue_item(identifier)["status"], "UPLOADED")
        self.assertEqual((destination / "Obras" / Path(protected).name).read_bytes(), Path(protected).read_bytes())
        self.assertEqual(controller._sync_offline_backlog()["documents"], 0)
