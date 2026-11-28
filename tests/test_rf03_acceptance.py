import unittest

from src.capture_context import (
    CaptureContextError,
    DesktopSessionContext,
    SESSION_REQUIRED_ERROR,
    WORKSPACE_NOT_ASSIGNED_ERROR,
    require_active_capture_context,
    validate_selected_workspace,
)
from rf03_test_support import WorkspaceDatabaseStub


class CaptureContextAcceptanceTests(unittest.TestCase):
    def test_revoca_el_espacio_y_vuelve_a_bloquear(self):
        workspace = {"id": "espacio-1", "name": "Obras 2026"}
        database = WorkspaceDatabaseStub([workspace])
        context = DesktopSessionContext(user={"id": "operador-1"})
        context.set_workspace(workspace)
        context.start_session("captura-1")

        self.assertEqual(require_active_capture_context(database, context)[1], "captura-1")

        context.end_session()
        database.workspaces.clear()

        with self.assertRaisesRegex(CaptureContextError, WORKSPACE_NOT_ASSIGNED_ERROR):
            validate_selected_workspace(database, context)

        self.assertIsNone(context.workspace)
        with self.assertRaisesRegex(CaptureContextError, SESSION_REQUIRED_ERROR):
            require_active_capture_context(database, context)
