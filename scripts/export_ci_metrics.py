
import json
import os
import xml.etree.ElementTree as ET

from datetime import datetime
from pathlib import Path


# obtener la cobertura real de pytest
coverage_files = list(
    Path("deployment/quality").rglob("coverage.xml")
)

if len(coverage_files) != 1:
    raise RuntimeError("No se encontro un informe de cobertura unico")

coverage = ET.parse(coverage_files[0]).getroot()

coverage_percent = float(coverage.attrib["line-rate"]) * 100


# obtener los resultados del despliegue
report = json.loads(
    Path("deployment/report.json").read_text(encoding="utf-8")
)

if report["status"] != "success":
    raise RuntimeError("El despliegue no fue exitoso")

started_at = datetime.fromisoformat(report["started_at"])
validated_at = datetime.fromisoformat(report["validated_at"])

deployment_seconds = (
    validated_at - started_at
).total_seconds()

if not 0 <= coverage_percent <= 100 or deployment_seconds < 0:
    raise ValueError("Metricas fuera del rango esperado")


# generar metricas compatibles con prometheus
output = Path("deployment/ci_metrics.prom")

output.write_text(
    "# HELP ci_test_coverage_percent Cobertura de pruebas\n"
    "# TYPE ci_test_coverage_percent gauge\n"
    f"ci_test_coverage_percent {coverage_percent:.2f}\n"
    "# HELP ci_deployment_duration_seconds Tiempo hasta validar el despliegue\n"
    "# TYPE ci_deployment_duration_seconds gauge\n"
    f"ci_deployment_duration_seconds {deployment_seconds:.3f}\n"
    "# HELP ci_pipeline_run_number Numero de ejecucion del pipeline\n"
    "# TYPE ci_pipeline_run_number gauge\n"
    f"ci_pipeline_run_number {int(os.environ['GITHUB_RUN_NUMBER'])}\n",
    encoding="utf-8",
)

print(output.read_text(encoding="utf-8"))


# presentar resultados en github actions
if os.environ.get("GITHUB_STEP_SUMMARY"):
    with open(
        os.environ["GITHUB_STEP_SUMMARY"],
        "a",
        encoding="utf-8",
    ) as summary:
        summary.write(
            "\n## Indicadores CI/CD\n\n"
            "| Indicador | Resultado |\n"
            "|---|---:|\n"
            f"| Cobertura de pruebas | {coverage_percent:.2f}% |\n"
            f"| Tiempo de despliegue y validacion | {deployment_seconds:.3f} s |\n"
        )
