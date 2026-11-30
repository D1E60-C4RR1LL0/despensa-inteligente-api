# Política de calidad de la API

Política acordada para este proyecto, basada en los contenidos de semanas 8–9 y la rúbrica IE2/IE3. El 80% se adopta como decisión del proyecto; la pauta no impone ese porcentaje. Esta documentación de asistencia se elaboró con Codex y debe ser validada por el equipo.

## Condiciones para integrar y desplegar

1. Todas las pruebas automatizadas deben aprobar.
2. La cobertura global de sentencias de los módulos de la API debe ser al menos 80%, según `.coveragerc`.
3. Snyk Code y Snyk Open Source deben aprobar con el umbral de severidad `high` configurado.
4. La imagen Docker de la API debe construirse, aprobar el análisis de Snyk Container con umbral `high` y superar la auditoría Compose. Las vulnerabilidades altas o críticas y los errores de ejecución del análisis deben bloquear el avance al despliegue.
5. El despliegue de revisión debe confirmar identidad de imagen, funcionamiento, límites efectivos de recursos sin OOM/reinicios observados, muestras válidas de API/MySQL y limpieza. La comparación de capacidad debe completar cuatro repeticiones comparables con respuestas correctas; no se exige una mejora de velocidad para aprobar. El [README](../../README.md#despliegue-automático-simulado) describe el escenario y los artefactos que conservan sus resultados.
6. `develop` y `main` requieren Pull Request, rama actualizada, conversaciones resueltas y los checks `pruebas`, `seguridad`, `imagen` y `despliegue` aprobados. Las protecciones también se aplican a administradores.

La política de ramas queda descrita en [branch-protection.json](branch-protection.json). Guardar ese JSON en Git no aplica las reglas: su estado efectivo debe verificarse en GitHub. Se exige pasar por PR, con cero aprobaciones externas obligatorias; esta decisión mantiene operable el flujo del repositorio sin presentar los checks ni una revisión propia como aprobación independiente de otro integrante. Los force push y el borrado de las dos ramas estables están deshabilitados.

## Alcance de la medición

Se mide `app`, `config`, `models`, `routes`, `schemas` y `utils`. La cobertura es global de sentencias, no cobertura de ramas, código nuevo, infraestructura ni un mínimo individual por módulo. Los scripts de despliegue, Alembic y las pruebas se validan mediante sus comprobaciones específicas; no se contabilizan dentro de ese porcentaje de API.

Un promedio suficiente no reemplaza los casos críticos. Se priorizan autenticación/roles/JWT, modificaciones de inventario, referencias válidas, rechazo de duplicados, actualizaciones parciales y conservación de proveedores/ubicaciones con registros asociados. No se eliminan archivos o casos del alcance para aumentar la métrica.

## Tipos de pruebas

| Tipo | Archivos o ejecución | Qué verifica |
|---|---|---|
| Unitarias o aisladas | `test_token_utils.py`, `test_compose_env.py`, `test_deployment_identity.py`, `test_resource_limits.py`, `test_capacity_comparison.py` | Reglas JWT sin red/BD; generación de configuración en archivos temporales; rechazo de imagen/revisión con Docker sustituido por un doble; límites/OOM/reinicios; comparación de cargas e integridad de respuestas. |
| Integración API/BD | Autenticación, categorías, productos, proveedores, ubicaciones, stock, movimientos y modelos | Comportamiento HTTP y persistencia/reglas de inventario usando SQLite de prueba. |
| Integración de configuración/migraciones | `test_jwt_configuration.py`, `test_migrations.py` | Procesos Python aislados, entorno, Alembic y esquema de prueba. |
| Integración en contenedores | `audit_compose.py` y `deploy_simulated.py` | API/MySQL, migraciones, persistencia, identidad, funcionamiento y limpieza en Docker. |

La suite completa contiene distintos tipos; no se presenta su total como cantidad de pruebas unitarias puras.

## Ejecución y evidencias

Desde la raíz en PowerShell, con el entorno de desarrollo instalado:

```powershell
$env:DATABASE_URL = 'sqlite:///:memory:'
.\venv\Scripts\python.exe -m pytest --cov --cov-config=.coveragerc --cov-report=term-missing --cov-report=xml:.quality-reports/coverage.xml --cov-report=html:.quality-reports/html --junitxml=.quality-reports/junit.xml
```

Para ejecutar solo el grupo aislado durante el desarrollo:

```powershell
.\venv\Scripts\python.exe -m pytest tests/test_token_utils.py tests/test_compose_env.py tests/test_deployment_identity.py tests/test_resource_limits.py tests/test_capacity_comparison.py
```

El primer comando coincide con el control de CI. Un fallo de prueba o del umbral devuelve un estado fallido e impide avanzar a imagen/despliegue. El artefacto `quality-<SHA>` conserva JUnit, XML y HTML durante 30 días, también ante fallos cuando se generan archivos. No se versionan el archivo de datos de cobertura ni las bases de prueba. Los resultados se consultan en [Actions](https://github.com/D1E60-C4RR1LL0/despensa-inteligente-api/actions); el [README](../../README.md#trazabilidad-y-evidencias-cicd) explica cómo relacionarlos con el commit y despliegue.



## Control de seguridad de imágenes Docker

- La imagen de la API se analiza después de su construcción.
- El análisis se realiza sobre la misma imagen que posteriormente será auditada y transferida al job de despliegue.
- El umbral de severidad establecido es `high`.
- Un código de salida distinto de cero bloquea el pipeline.
- Los reportes JSON se conservan durante 30 días cuando se generan.
- La corrección de vulnerabilidades debe verificarse mediante un nuevo escaneo.
- Los cambios de imagen base deben superar las validaciones funcionales correspondientes.
- Las referencias SHA-256 de las imágenes base deben revisarse y actualizarse cuando corresponda.



## Integración de SonarQube Cloud - E3

El análisis de SonarQube Cloud se incorpora al job
pruebas de GitHub Actions.

- Quality Gate: Sonar way.
- Cobertura mínima de Pytest: 80%.
- Importación del informe coverage.xml.
- Quality Gate obligatorio mediante sonar.qualitygate.wait.
- Bloqueo de imagen y despliegue ante incumplimientos.
- Protección de las ramas main y develop.

La integración fue validada mediante el PR #29
y el pipeline #57.

## Demostración de incumplimiento controlado - IE6

Se creó la rama feature/e3-prueba-bloqueo para
introducir temporalmente un error en la métrica
de disponibilidad de MySQL.

La prueba test_inventory_database_failure detectó
el comportamiento incorrecto.

Resultados del pipeline #62:

| Control | Resultado |
|---|---|
| Pruebas automatizadas | Failure |
| Seguridad Snyk | Success |
| Construcción de imagen | Skipped |
| Despliegue | Skipped |
| Integración del PR | Bloqueada |

El PR #31 corresponde exclusivamente a una
demostración de incumplimiento y no debe fusionarse.

El código de las ramas estables permanece sin
el error introducido para la demostración.

Las evidencias se encuentran en capturas/E3/.
