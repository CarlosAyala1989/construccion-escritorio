import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import run_single_test as reporting


class ReporterTests(unittest.TestCase):
    def test_fallo_y_omitido_generan_metricas_y_junit_sin_falso_exito(self):
        class ControlledCases(unittest.TestCase):
            def test_fallo(self):
                self.assertEqual(1, 2)

            @unittest.skip("caso controlado")
            def test_omitido(self):
                pass

        with tempfile.TemporaryDirectory() as temporary:
            with patch.dict("os.environ", {"RF_RESULTS_DIR": temporary}):
                suite = unittest.defaultTestLoader.loadTestsFromTestCase(ControlledCases)
                with patch.object(reporting.unittest.defaultTestLoader, "discover", return_value=suite):
                    with patch("sys.stdout", io.StringIO()), patch("sys.stderr", io.StringIO()):
                        status = reporting.run_category("test_rf03_unit.py")
            self.assertEqual(status, 1)
            prefix = Path(temporary) / "rf03-unit"
            report = json.loads(prefix.with_suffix(".json").read_text())
            self.assertEqual(report["status"], "failed")
            self.assertEqual(report["counts"]["tests"], 2)
            self.assertEqual(report["counts"]["failed"], 1)
            self.assertEqual(report["counts"]["skipped"], 1)
            self.assertGreater(report["metrics"]["wallMilliseconds"], 0)
            if reporting.resource:
                self.assertGreater(report["metrics"]["maxRssMiB"], 0)
            self.assertIn("<failure>", Path(f"{prefix}.junit.xml").read_text())
            self.assertIn("Por qué importa:", prefix.with_suffix(".log").read_text())

    def test_sin_getrusage_no_inventa_ceros(self):
        metrics = reporting.resource_metrics(None, None, 10)
        self.assertIsNone(metrics["maxRssMiB"])
        self.assertIsNone(metrics["cpuUserMilliseconds"])

    def test_no_admite_patrones_ni_multiples_archivos(self):
        for filename in ("test_rf*.py", "../test_rf03_unit.py", "test_rf03_unit.py test_rf07_unit.py"):
            with self.subTest(filename=filename):
                with self.assertRaises(ValueError):
                    reporting.run_category(filename)
        execution = subprocess.run([sys.executable, str(reporting.TESTS_DIR / "run_single_test.py"), "test_rf03_unit.py", "test_rf07_unit.py"], capture_output=True)
        self.assertEqual(execution.returncode, 2)

    def test_ningun_caso_descubierto_es_un_fallo(self):
        with tempfile.TemporaryDirectory() as temporary:
            with patch.dict("os.environ", {"RF_RESULTS_DIR": temporary}):
                with patch.object(reporting.unittest.defaultTestLoader, "discover", return_value=unittest.TestSuite()):
                    with patch("sys.stdout", io.StringIO()), patch("sys.stderr", io.StringIO()):
                        self.assertEqual(reporting.run_category("test_rf03_unit.py"), 1)
            report = json.loads((Path(temporary) / "rf03-unit.json").read_text())
            self.assertEqual(report["counts"]["tests"], 0)
            self.assertEqual(report["status"], "failed")

    def test_categoria_omitida_por_completo_no_acredita_el_requisito(self):
        class SkippedCase(unittest.TestCase):
            @unittest.skip("simulación de dependencia ausente")
            def test_omitido(self):
                pass

        with tempfile.TemporaryDirectory() as temporary:
            with patch.dict("os.environ", {"RF_RESULTS_DIR": temporary}):
                suite = unittest.defaultTestLoader.loadTestsFromTestCase(SkippedCase)
                with patch.object(reporting.unittest.defaultTestLoader, "discover", return_value=suite):
                    with patch("sys.stdout", io.StringIO()), patch("sys.stderr", io.StringIO()):
                        self.assertEqual(reporting.run_category("test_rf03_unit.py"), 1)
            report = json.loads((Path(temporary) / "rf03-unit.json").read_text())
            self.assertEqual(report["counts"]["passed"], 0)
            self.assertEqual(report["counts"]["skipped"], 1)
