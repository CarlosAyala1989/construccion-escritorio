from unittest.mock import Mock
from rf_test_support import RFTestCase, controller


class RF13FunctionalTests(RFTestCase):
    def test_bucle_automatico_detecta_reconexion_sin_intervencion_ui(self):
        self.replace(self.db, "is_online", Mock(side_effect=[False, True]))
        synchronize = self.replace(controller, "_sync_offline_backlog",
                                   Mock(return_value={"documents": 1, "logs": 0}))
        waits = []

        def finish_after_second_wait(_timeout):
            waits.append(True)
            if len(waits) == 2:
                controller._sync_stop_event.set()

        self.replace(controller._sync_wakeup_event, "wait", finish_after_second_wait)
        controller._background_sync_loop()
        self.assertEqual(self.db.is_online.call_count, 2)
        synchronize.assert_called_once_with()
