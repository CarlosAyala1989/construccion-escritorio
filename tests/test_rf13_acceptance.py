from unittest.mock import Mock
from rf_test_support import RFTestCase, controller


class RF13AcceptanceTests(RFTestCase):
    def test_inicia_un_solo_hilo_daemon_y_despierta_al_detener(self):
        thread = Mock()
        thread.is_alive.return_value = True
        factory = self.replace(controller.threading, "Thread", Mock(return_value=thread))
        controller.start_background_sync()
        controller.start_background_sync()
        factory.assert_called_once_with(target=controller._background_sync_loop,
                                        name="docuzen-background-sync", daemon=True)
        thread.start.assert_called_once_with()
        controller.stop_background_sync()
        self.assertTrue(controller._sync_stop_event.is_set())
        self.assertTrue(controller._sync_wakeup_event.is_set())

    def test_ciclo_concurrente_no_duplica_transferencias(self):
        self.replace(self.db, "is_online", Mock(return_value=True))
        factory = self.replace(controller, "CloudUploader", Mock())
        controller._sync_lock.acquire()
        try:
            self.assertEqual(controller._sync_offline_backlog(), {"documents": 0, "logs": 0})
            factory.assert_not_called()
        finally:
            controller._sync_lock.release()
