import unittest

from src.capture_context import (
    CaptureContextError,
    DesktopSessionContext,
    WORKSPACE_REQUIRED_ERROR,
    require_active_capture_context,
    validate_selected_workspace,
)
from rf03_test_support import WorkspaceDatabaseStub


class CaptureContextFunctionalTests(unittest.TestCase):
    def test_habilita_la_captura_con_un_espacio_valido(self):
        workspace = {"id": "espacio-1", "name": "Obras 2026"}
        database = WorkspaceDatabaseStub([workspace])
        context = DesktopSessionContext(user={"id": "operador-1"})

        with self.assertRaisesRegex(CaptureContextError, WORKSPACE_REQUIRED_ERROR):
            validate_selected_workspace(database, context)

        context.set_workspace(workspace)
        context.start_session("captura-1")
        selected_workspace, session_id = require_active_capture_context(database, context)

        self.assertEqual(selected_workspace["id"], "espacio-1")
        self.assertEqual(session_id, "captura-1")
