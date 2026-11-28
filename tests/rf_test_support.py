"""Fixtures RF con SQLite y archivos reales, siempre en directorios desechables.

Se aíslan las rutas antes de importar servicios que crean directorios al cargar.
Las únicas fronteras simuladas son MySQL, hardware, OCR externo y la UI Eel.
"""

import importlib
import json
import os
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch


with tempfile.TemporaryDirectory(prefix="docuzen-rf-import-") as _import_dir:
    with patch.dict(os.environ, {"GOBERNANZA_DATA_DIR": _import_dir}):
        from src import app_paths
        from src.core import local_crypto, secure_file_writer
        from src.core.crypto_engine import CryptoEngine
        from src.core.ocr_engine import OCREngine
        from src.core.vision_engine import VisionEngine
        from src.database import sqlite_manager
        from src.hardware import scanner as scanner_module
        from src.sync import cloud_uploader

        with patch.object(sqlite_manager, "_mysql_config_from_env", return_value={}):
            controller = importlib.import_module("src.controller")

from PyPDF2 import PdfReader, PdfWriter


WORKSPACE = {
    "id": "espacio-1",
    "name": "Obras 2026",
    "defaultPassword": "clave-base-sintetica",
    "cloudPath": "Google Drive: pruebas",
}
SEMANTIC = {
    "id": "regla-ocr", "type": "SEMANTIC", "target": "RESERVADO",
    "password": "clave-ocr-sintetica", "priority": 999, "workspaceId": None,
}
VISUAL = {
    "id": "regla-visual", "type": "VISUAL", "target": "SELLO",
    "password": "clave-visual-sintetica", "priority": 1, "workspaceId": None,
}


class RFTestCase(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix="docuzen-rf-")
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.patch_env = patch.dict(os.environ, {
            "GOBERNANZA_DATA_DIR": str(self.root),
            "GOBERNANZA_LOCAL_ENCRYPTION_KEY": "secreto-exclusivo-de-pruebas-rf",
        })
        self.patch_env.start()
        self.addCleanup(self.patch_env.stop)
        for name in ("DATA_DIR", "TEMPLATES_DIR", "TEMP_WORKSPACE_DIR", "WATCH_DIR",
                     "PROCESSED_DIR", "PENDING_REVIEW_DIR", "CLOUD_OUTPUT_DIR"):
            directory = self.root / name.lower()
            directory.mkdir()
            self.replace(app_paths, name, str(directory))
        self.replace(sqlite_manager, "SQLITE_PATH", str(self.root / "cola.db"))
        self.replace(sqlite_manager, "_mysql_config_from_env", lambda: {})
        self.db = sqlite_manager.DatabaseManager()
        self.replace(self.db, "get_mysql", Mock(return_value=None))
        self.replace(local_crypto, "LOCAL_KEY_FILE", str(self.root / ".test.key"))
        self.replace(local_crypto, "DATA_DIR", str(self.root))
        self.replace(scanner_module, "TEMP_ROOT_DIR", app_paths.TEMP_WORKSPACE_DIR)
        self.replace(scanner_module, "WATCH_DIR", app_paths.WATCH_DIR)
        self.replace(cloud_uploader, "PROCESSED_DIR", app_paths.PROCESSED_DIR)
        self.replace(cloud_uploader, "CLOUD_OUTPUT_DIR", app_paths.CLOUD_OUTPUT_DIR)
        self.writer = secure_file_writer.SecureFileWriter
        self.replace(self.writer, "_session_keys", {})
        self.replace(self.writer, "_active_session_id", None)
        self.writer.begin_session("captura-prueba")
        self.scanner = scanner_module.ScannerManager()
        self.replace(controller, "db", self.db)
        self.replace(controller, "scanner", self.scanner)
        self.replace(controller, "OUTPUT_DIR", app_paths.PROCESSED_DIR)
        self.replace(controller, "PENDING_DIR", app_paths.PENDING_REVIEW_DIR)
        self.replace(controller, "ocr", OCREngine())
        self.replace(controller, "vision", VisionEngine())
        self.replace(controller, "crypto", CryptoEngine())
        self.replace(controller, "eel", Mock())
        self.replace(controller, "_sync_lock", threading.Lock())
        self.replace(controller, "_sync_thread", None)
        self.replace(controller, "_sync_stop_event", threading.Event())
        self.replace(controller, "_sync_wakeup_event", threading.Event())
        self.replace(controller, "capture_context", controller.DesktopSessionContext())
        controller.capture_context.set_user({"id": "operador-1", "name": "Operador"})
        self.workspace = dict(WORKSPACE)
        self.db._set_cached("workspaces", json.dumps([self.workspace]))

    def replace(self, target, name, value):
        replacement = patch.object(target, name, value)
        replacement.start()
        self.addCleanup(replacement.stop)
        return value

    def pdf(self, name="entrada.pdf", pages=1):
        destination = self.root / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        writer = PdfWriter()
        for _ in range(pages):
            writer.add_blank_page(width=200, height=200)
        with destination.open("wb") as output:
            writer.write(output)
        return str(destination)

    def protected_pdf(self, name="protegido.pdf", password=None):
        destination = self.root / name
        source = self.pdf("fuente.pdf")
        if not CryptoEngine().encrypt_pdf(source, str(destination), password or WORKSPACE["defaultPassword"]):
            raise RuntimeError("No se pudo preparar el PDF cifrado de prueba")
        return str(destination)

    def pipeline(self, text="RESERVADO", policies=None, visual=None):
        self.replace(controller.ocr, "extract_text_from_pdf", Mock(return_value=text))
        self.replace(controller.vision, "check_document", Mock(return_value=visual))
        self.replace(self.db, "get_security_policies", Mock(return_value=policies or []))
        self.replace(self.db, "get_nomenclatures", Mock(return_value=[]))

    def pending_correction(self):
        source = self.pdf()
        encrypted = str(self.root / "pendiente.pdf")
        self.writer.write_secure(source, encrypted)
        identifier = self.db.add_to_queue(encrypted, "pendiente.pdf", WORKSPACE["id"], WORKSPACE["name"])
        self.db.update_queue_item(identifier, status="PENDING_REVIEW")
        self.replace(self.db, "get_user_workspaces", Mock(return_value=[self.workspace]))
        return identifier, encrypted

    def audit_rows(self):
        connection = self.db.get_sqlite()
        try:
            return [dict(row) for row in connection.execute("SELECT * FROM local_audit_log ORDER BY rowid")]
        finally:
            connection.close()


class RemoteAuditConnection:
    """Doble de MySQL: confirma por ID y puede fallar antes de confirmar."""

    def __init__(self, fail=False):
        self.rows = {}
        self.fail = fail
        self.executions = []

    def is_connected(self):
        return True

    def cursor(self):
        return self

    def execute(self, sql, values):
        self.executions.append((sql, values))
        if self.fail:
            raise OSError("Servidor SaaS no disponible")
        self.rows.setdefault(values[0], values)

    def commit(self):
        pass

    def close(self):
        pass
