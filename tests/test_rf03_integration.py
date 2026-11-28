import unittest

from src.capture_context import DesktopSessionContext, validate_selected_workspace
from rf03_test_support import WorkspaceDatabaseStub


class CaptureContextIntegrationTests(unittest.TestCase):
    def test_valida_y_actualiza_el_espacio_asignado(self):
        assigned_workspace = {"id": "espacio-1", "name": "Obras 2026"}
        database = WorkspaceDatabaseStub([assigned_workspace])
        context = DesktopSessionContext(
            user={"id": "operador-1"},
            workspace={"id": "espacio-1", "name": "Nombre antiguo"},
        )

        result = validate_selected_workspace(database, context)

        self.assertEqual(result, assigned_workspace)
        self.assertIs(context.workspace, assigned_workspace)
        self.assertEqual(database.calls, 1)
