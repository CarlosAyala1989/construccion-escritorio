import unittest

from src.capture_context import (
    CaptureContextError,
    DesktopSessionContext,
    SESSION_REQUIRED_ERROR,
    require_active_capture_context,
)


class CaptureContextUnitTests(unittest.TestCase):
    def test_bloquea_la_captura_sin_sesion(self):
        context = DesktopSessionContext(user={"id": "operador-1"})

        with self.assertRaisesRegex(CaptureContextError, SESSION_REQUIRED_ERROR):
            require_active_capture_context(None, context)
