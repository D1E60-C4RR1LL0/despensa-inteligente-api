
# Despliegue en AWS EC2

## Infraestructura

- Plataforma: AWS Academy Learner Lab.
- Región: us-east-1.
- Instancia: t3.medium.
- Sistema operativo: Amazon Linux 2023.
- CPU: 2 vCPU.
- Memoria: 4 GB.
- Almacenamiento: 20 GB.
- Docker Engine: 25.0.14.
- Docker Compose: 5.6.0.
- Perfil IAM: LabInstanceProfile.

## Despliegue

Se utiliza Docker Compose para orquestar los servicios
de Despensa Inteligente API en una instancia EC2.

La configuración se divide en tres archivos:

- docker-compose.yml
- docker-compose.observabilidad.yml
- docker-compose.aws.yml

La imagen de la aplicación se obtiene desde los
artefactos generados por GitHub Actions, después de
superar las validaciones del pipeline CI/CD.

Pipeline utilizado: #53.

Imagen desplegada:

inventory-api:bd5a0b8ed5cc6212e542f357babc5211af7bb218

No se reconstruye la imagen durante el despliegue.

## Servicios desplegados

| Servicio | Función |
|---|---|
| FastAPI | API REST de inventario |
| MySQL | Base de datos persistente |
| Alembic | Migraciones de base de datos |
| Prometheus | Recolección de métricas |
| Grafana | Visualización de indicadores |
| cAdvisor | Monitoreo de recursos Docker |

## Seguridad

- Acceso mediante SSH con clave privada.
- Restricción del puerto SSH mediante Security Group.
- Servicios publicados únicamente en localhost.
- Acceso remoto mediante túneles SSH.
- Credenciales independientes del entorno local.
- Archivo .env.compose excluido del repositorio.
- Autenticación AWS mediante perfil IAM de EC2.

## CloudWatch Logs

Grupo de registros:

/despensa-inteligente/e3

Flujos configurados:

- api
- mysql
- migraciones
- prometheus
- grafana
- cadvisor

Se utiliza el controlador awslogs de Docker en modo
no bloqueante, con un búfer de 4 MB.

La retención de los registros es de siete días.

Se comprobó la recepción de registros reales de los
seis servicios, incluyendo solicitudes HTTP 200 y 404.

## Automatización

El script scripts/deploy_aws.sh permite:

1. Comprobar los requisitos del entorno.
2. Verificar la existencia de la imagen Docker.
3. Validar la configuración de Docker Compose.
4. Desplegar los servicios sin reconstruir la imagen.
5. Comprobar la disponibilidad de la infraestructura.
6. Medir el tiempo de ejecución.
7. Informar el resultado mediante códigos de salida.

Ejecución:

    bash scripts/deploy_aws.sh inventory-api:bd5a0b8ed5cc6212e542f357babc5211af7bb218

## Resultados de validación

| Validación | Resultado |
|---|---|
| FastAPI | HTTP 200 |
| MySQL | Operativo |
| Migraciones | Exit code 0 |
| Prometheus | Ready |
| Grafana | Operativo |
| cAdvisor | Healthy |
| CloudWatch Logs | Seis servicios integrados |
| Recuperación tras reinicio | Exitosa |
| Reaplicación automatizada | 5 segundos |

## Limitaciones

- El entorno depende de la disponibilidad y presupuesto
  de AWS Academy.
- La dirección IP pública puede cambiar tras reiniciar EC2.
- El despliegue automatizado se ejecuta desde EC2 y no
  directamente desde GitHub Actions.
- El controlador de registros no bloqueante puede perder
  eventos si se agota su búfer.
- La detección de eventos OOM de cAdvisor no está disponible
  en la configuración actual.

## Evidencias

Las capturas de las validaciones se encuentran en
el directorio capturas/E3/.
