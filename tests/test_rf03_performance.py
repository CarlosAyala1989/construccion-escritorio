import time
import unittest

from src.capture_context import DesktopSessionContext, require_active_capture_context
from rf03_test_support import WorkspaceDatabaseStub


class CaptureContextPerformanceTests(unittest.TestCase):
    def test_valida_mil_ciclos_sin_bloqueos(self):
        iteration_count = 1000
        workspace = {"id": "espacio-1", "name": "Obras 2026"}
        database = WorkspaceDatabaseStub([workspace])
        context = DesktopSessionContext(
            user={"id": "operador-1"},
            workspace=workspace,
            session_id="captura-1",
        )
        started_at = time.perf_counter()

        for _ in range(iteration_count):
            require_active_capture_context(database, context)

        elapsed_seconds = time.perf_counter() - started_at

        self.assertEqual(database.calls, iteration_count)
        self.assertLess(elapsed_seconds, 5)
