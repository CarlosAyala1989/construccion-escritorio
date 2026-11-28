"""Ejecuta exactamente una categoría RF y genera contexto, métricas y reportes.

No requiere paquetes adicionales. Las mediciones de recursos usan getrusage
en Unix; si la plataforma no lo ofrece, se informa N/D en vez de un cero falso.
"""

import contextlib
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import platform
import re
import sys
import time
import traceback
import unittest
import xml.etree.ElementTree as ET

try:
    import resource
except ImportError:
    resource = None


TESTS_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = TESTS_DIR.parent
RESOURCE_SCOPE = (
    "Tiempo y CPU de la ejecución completa, incluido el arranque y los descendientes esperados. "
    "RSS es el máximo de un proceso, no la suma simultánea del árbol. "
    "I/O expresa operaciones de bloque, no bytes. N/D significa que la plataforma no ofrece esa medición."
)


def resource_snapshot():
    if resource is None:
        return None
    return (resource.getrusage(resource.RUSAGE_SELF), resource.getrusage(resource.RUSAGE_CHILDREN))


def resource_metrics(before, after, elapsed_ms):
    fields = {
        "blockInputs": "ru_inblock", "blockOutputs": "ru_oublock",
        "voluntaryContextSwitches": "ru_nvcsw", "involuntaryContextSwitches": "ru_nivcsw",
        "majorPageFaults": "ru_majflt", "minorPageFaults": "ru_minflt",
    }
    output = {name: None for name in (*fields, "cpuUserMilliseconds", "cpuSystemMilliseconds", "cpuPercent", "maxRssMiB")}
    if before is None or after is None:
        return output
    for name, attribute in fields.items():
        output[name] = sum(getattr(end, attribute) - getattr(start, attribute) for start, end in zip(before, after))
    for name, attribute in (("cpuUserMilliseconds", "ru_utime"), ("cpuSystemMilliseconds", "ru_stime")):
        output[name] = 1000 * sum(getattr(end, attribute) - getattr(start, attribute) for start, end in zip(before, after))
    output["cpuPercent"] = (output["cpuUserMilliseconds"] + output["cpuSystemMilliseconds"]) / elapsed_ms * 100 if elapsed_ms else 0
    # macOS expresa ru_maxrss en bytes; Linux, en KiB. Es un pico de proceso.
    divisor = 1024 * 1024 if sys.platform == "darwin" else 1024
    output["maxRssMiB"] = max(item.ru_maxrss for item in after) / divisor
    return output


class Tee:
    def __init__(self, original, log):
        self.original = original
        self.log = log
        self.output_bytes = 0

    def write(self, text):
        self.output_bytes += len(text.encode("utf-8"))
        self.original.write(text)
        self.log.write(text)
        return len(text)

    def flush(self):
        self.original.flush()
        self.log.flush()

    def isatty(self):
        return False


class MeasuredResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.cases = []
        self.current = None

    def startTest(self, test):
        super().startTest(test)
        self.current = {"name": test.id(), "status": "passed", "durationMilliseconds": 0, "error": None}
        self.cases.append(self.current)
        self.case_started = time.perf_counter()

    def stopTest(self, test):
        self.current["durationMilliseconds"] = (time.perf_counter() - self.case_started) * 1000
        super().stopTest(test)

    def record_error(self, err):
        self.current["status"] = "failed"
        self.current["error"] = "".join(traceback.format_exception(*err))

    def addFailure(self, test, err):
        self.record_error(err)
        super().addFailure(test, err)

    def addError(self, test, err):
        self.record_error(err)
        super().addError(test, err)

    def addSubTest(self, test, subtest, err):
        if err is not None:
            self.record_error(err)
        super().addSubTest(test, subtest, err)

    def addSkip(self, test, reason):
        if self.current is not None:
            self.current.update(status="skipped", error=reason)
        super().addSkip(test, reason)

    def addExpectedFailure(self, test, err):
        self.current.update(status="todo", error="Fallo esperado")
        super().addExpectedFailure(test, err)

    def addUnexpectedSuccess(self, test):
        self.current.update(status="failed", error="Éxito inesperado de un caso marcado como fallo esperado")
        super().addUnexpectedSuccess(test)


def decimal(value):
    return "N/D" if value is None else f"{value:.2f}"


def context_text(context):
    checks = "\n".join(f"  - {item}" for item in context["checks"])
    return (
        f"\n=== {context['requirementId']} · {context['categoryLabel']} · escritorio ===\n"
        f"Requerimiento: {context['title']}\nObjetivo: {context['requirement']}\n"
        f"Preparación: {context['preparation']}\nQué hace: {context['scenario']}\n"
        f"Comprobaciones:\n{checks}\nPor qué importa: {context['importance']}\nAlcance: {context['scope']}\n\n"
    )


def metric_rows(report):
    m, c = report["metrics"], report["counts"]
    def available(value):
        return "N/D" if value is None else value
    return [
        ("Resultado", "APROBADA" if report["status"] == "passed" else "FALLIDA"),
        ("Casos / aprobados / fallidos / omitidos", f"{c['tests']} / {c['passed']} / {c['failed']} / {c['skipped']}"),
        ("Aprobación", f"{decimal(m['passPercentage'])} %"),
        ("Tiempo total (incluye arranque)", f"{decimal(m['wallMilliseconds'])} ms"),
        ("Tiempo informado por el motor", f"{decimal(m['engineMilliseconds'])} ms"),
        ("CPU usuario / sistema", f"{decimal(m['cpuUserMilliseconds'])} / {decimal(m['cpuSystemMilliseconds'])} ms"),
        ("CPU media (un núcleo = 100 %)", f"{decimal(m['cpuPercent'])} %"),
        ("Pico RSS de un proceso", f"{decimal(m['maxRssMiB'])} MiB"),
        ("I/O: entradas / salidas de bloque", f"{available(m['blockInputs'])} / {available(m['blockOutputs'])}"),
        ("Cambios de contexto voluntarios / involuntarios", f"{available(m['voluntaryContextSwitches'])} / {available(m['involuntaryContextSwitches'])}"),
        ("Fallos de página mayores / menores", f"{available(m['majorPageFaults'])} / {available(m['minorPageFaults'])}"),
        ("Salida de pruebas capturada", f"{m['outputBytes']} bytes"),
        ("Código de salida", report["exitCode"]),
    ] + ([("Unidades sintéticas por segundo (incluye arranque)", f"{decimal(m['unitsPerSecond'])} {report['context']['workload']['unit']}/s")] if m["unitsPerSecond"] is not None else [])


def report_markdown(report):
    context = report["context"]
    def safe(value):
        return str(value).replace("|", "\\|").replace("\n", " ")
    metrics = "\n".join(f"| {safe(key)} | {safe(value)} |" for key, value in metric_rows(report))
    cases = "\n".join(f"| {safe(item['name'])} | {item['status']} | {decimal(item['durationMilliseconds'])} ms |" for item in report["cases"])
    environment = report["environment"]
    return (
        f"# {context['requirementId']} — {context['categoryLabel']} (escritorio)\n\n**{context['title']}**\n\n{context['requirement']}\n\n"
        f"## Contexto\n\n- Preparación: {context['preparation']}\n- Ejecución: {context['scenario']}\n- Importancia: {context['importance']}\n- Alcance: {context['scope']}\n\n"
        f"## Resultado y métricas\n\n| Medida | Valor |\n|---|---|\n{metrics}\n\nMétodo: {report['measurement']}. {RESOURCE_SCOPE}\n\n"
        f"## Casos ejecutados\n\n| Caso | Estado | Tiempo |\n|---|---|---|\n{cases}\n\n"
        f"Entorno: {environment['runtime']}; {environment['platform']} {environment['release']}; {environment['architecture']}; {environment['logicalCpus']} CPU lógicas.\n\n"
        f"Inicio: {report['startedAt']}. Fin: {report['finishedAt']}.\n"
    )


def write_junit(report, destination):
    cases = report["cases"] or [{"name": "descubrimiento", "status": "failed", "durationMilliseconds": 0, "error": "No se descubrió ningún caso."}]
    root = ET.Element("testsuites")
    suite = ET.SubElement(root, "testsuite", name=report["context"]["id"], tests=str(len(cases)),
                          failures=str(sum(item["status"] == "failed" for item in cases)),
                          skipped=str(sum(item["status"] in {"skipped", "todo"} for item in cases)),
                          time=str(report["metrics"]["wallMilliseconds"] / 1000))
    for item in cases:
        case = ET.SubElement(suite, "testcase", name=item["name"], classname=report["context"]["requirementId"], time=str(item["durationMilliseconds"] / 1000))
        if item["status"] == "failed":
            ET.SubElement(case, "failure").text = item["error"] or "Comprobación fallida"
        elif item["status"] in {"skipped", "todo"}:
            ET.SubElement(case, "skipped").text = item["error"]
    ET.ElementTree(root).write(destination, encoding="utf-8", xml_declaration=True)


def run_category(filename):
    manifest = json.loads((TESTS_DIR / "rf-context.json").read_text(encoding="utf-8"))
    if not re.fullmatch(r"test_rf\d{2}_(unit|integration|functional|performance|acceptance)\.py", filename) or filename not in manifest["tests"]:
        raise ValueError("Indica un único archivo RF registrado en tests/rf-context.json; no se admiten patrones o rutas.")
    context = manifest["tests"][filename]
    result_dir = Path(os.getenv("RF_RESULTS_DIR", str(PROJECT_ROOT / "test-results"))).resolve()
    result_dir.mkdir(parents=True, exist_ok=True)
    prefix = result_dir / context["id"]
    started_at = datetime.now(timezone.utc).isoformat()
    started = time.perf_counter()
    before = resource_snapshot()
    os.chdir(PROJECT_ROOT)
    sys.path.insert(0, str(PROJECT_ROOT))
    with Path(f"{prefix}.log").open("w", encoding="utf-8") as log:
        header = context_text(context)
        print(header, end="", flush=True)
        log.write(header)
        stdout, stderr = Tee(sys.stdout, log), Tee(sys.stderr, log)
        with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
            suite = unittest.defaultTestLoader.discover(str(TESTS_DIR), pattern=filename)
            engine_started = time.perf_counter()
            result = unittest.TextTestRunner(stream=sys.stderr, verbosity=2, resultclass=MeasuredResult).run(suite)
            engine_elapsed_ms = (time.perf_counter() - engine_started) * 1000
        elapsed_ms = (time.perf_counter() - started) * 1000
        resources = resource_metrics(before, resource_snapshot(), elapsed_ms)
        counts = {"tests": result.testsRun, "passed": sum(item["status"] == "passed" for item in result.cases),
                  "failed": sum(item["status"] == "failed" for item in result.cases), "skipped": sum(item["status"] == "skipped" for item in result.cases),
                  "todo": sum(item["status"] == "todo" for item in result.cases), "cancelled": 0}
        passed = result.wasSuccessful() and result.testsRun > 0 and counts["passed"] > 0
        metrics = {**resources, "wallMilliseconds": elapsed_ms, "engineMilliseconds": engine_elapsed_ms,
                   "outputBytes": stdout.output_bytes + stderr.output_bytes,
                   "passPercentage": counts["passed"] / counts["tests"] * 100 if counts["tests"] else 0,
                   "unitsPerSecond": context["workload"]["amount"] / (elapsed_ms / 1000) if context["workload"] else None}
        report = {"schemaVersion": 1, "context": context, "status": "passed" if passed else "failed", "exitCode": 0 if passed else 1, "signal": None,
                  "startedAt": started_at, "finishedAt": datetime.now(timezone.utc).isoformat(), "counts": counts, "cases": result.cases, "metrics": metrics,
                  "measurement": "getrusage SELF + CHILDREN" if resource else "recursos no disponibles", "resourceScope": RESOURCE_SCOPE,
                  "environment": {"runtime": f"Python {platform.python_version()}", "platform": sys.platform, "release": platform.release(), "architecture": platform.machine(), "logicalCpus": os.cpu_count()},
                  "reportPrefix": os.path.relpath(prefix, PROJECT_ROOT), "error": "No se ejecutó ningún caso aprobado." if not passed and counts["failed"] == 0 else None}
        Path(f"{prefix}.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        Path(f"{prefix}.md").write_text(report_markdown(report), encoding="utf-8")
        write_junit(report, f"{prefix}.junit.xml")
        footer = f"\n=== RESULTADO Y MÉTRICAS · {context['id']} ===\n" + "\n".join(f"{key}: {value}" for key, value in metric_rows(report))
        footer += f"\n{RESOURCE_SCOPE}\nReportes: {report['reportPrefix']}.{{json,md,junit.xml,log}}\n@@RF_REPORT {json.dumps(report, ensure_ascii=False)}\n"
        print(footer, end="", flush=True)
        log.write(footer)
    return report["exitCode"]


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python tests/run_single_test.py test_<rf>_<categoria>.py", file=sys.stderr)
        sys.exit(2)
    try:
        sys.exit(run_category(sys.argv[1]))
    except (ValueError, OSError, json.JSONDecodeError) as error:
        print(f"No se pudo ejecutar la categoría: {error}", file=sys.stderr)
        sys.exit(2)
