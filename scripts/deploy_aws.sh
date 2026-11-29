
#!/usr/bin/env bash

set -euo pipefail

# ingresar a la raiz del proyecto
cd "$(dirname "$0")/.."

# utilizar una imagen previamente validada por ci/cd
export API_IMAGE="${1:?Indicar la imagen Docker validada}"

# comprobar los requisitos del despliegue
command -v docker >/dev/null
command -v python3 >/dev/null
command -v curl >/dev/null

docker image inspect "$API_IMAGE" >/dev/null

if [[ ! -f .env.compose ]]; then
    echo "Error: falta configurar .env.compose"
    exit 1
fi

# configurar los archivos compose del entorno aws
compose=(
    docker compose
    --env-file .env.compose
    -p inventory-e3
    -f docker-compose.yml
    -f docker-compose.observabilidad.yml
    -f docker-compose.aws.yml
)

echo "=== DESPLIEGUE DESPENSA INTELIGENTE AWS ==="
echo "Imagen: $API_IMAGE"

SECONDS=0

# validar la configuracion antes del despliegue
"${compose[@]}" config --quiet

# iniciar los servicios sin reconstruir la imagen
"${compose[@]}" up -d --no-build --pull missing

# comprobar la disponibilidad de los servicios
echo "=== VALIDANDO SERVICIOS ==="

for intento in {1..30}; do

    if curl -fsS --max-time 5 \
        http://127.0.0.1:8000/openapi.json >/dev/null &&
       curl -fsS --max-time 5 \
        http://127.0.0.1:8000/metrics/inventario |
        grep -q '^inventory_database_up 1.0$' &&
       curl -fsS --max-time 5 \
        http://127.0.0.1:9090/-/ready >/dev/null &&
       curl -fsS --max-time 5 \
        http://127.0.0.1:3000/api/health >/dev/null; then

        echo "FastAPI: OK"
        echo "MySQL: OK"
        echo "Prometheus: OK"
        echo "Grafana: OK"

        "${compose[@]}" ps -a

        echo "Tiempo de ejecucion: ${SECONDS} segundos"
        echo "Despliegue validado correctamente"

        exit 0
    fi

    sleep 4
done

echo "Error: los servicios no respondieron correctamente"
"${compose[@]}" ps -a

exit 1
