#!/bin/bash
# check_stack.sh — quick health/status check for your Docker stack

set -e

# Colors
GREEN="\033[0;32m"
RED="\033[0;31m"
YELLOW="\033[1;33m"
NC="\033[0m" # reset

echo -e "\n=== 🐳 Docker Containers (Health) ==="
docker ps --format "table {{.Names}}\t{{.Status}}\t{{.State}}\t{{.Ports}}" | grep -E "myapp|postgres|pgadmin|prometheus|grafana|portainer|traefik"

echo -e "\n=== 🌐 Internal Network Checks (traefik-net) ==="
docker run --rm --network traefik-net alpine sh -c "
  apk add --no-cache -q curl postgresql-client >/dev/null 2>&1

  echo '[myapp]'; curl -s -o /dev/null -w '%{http_code}\n' http://myapp:8000
  echo '[pgAdmin]'; curl -s -o /dev/null -w '%{http_code}\n' http://pgadmin:80
  echo '[Prometheus]'; curl -s -o /dev/null -w '%{http_code}\n' http://prometheus:9090
  echo '[Grafana]'; curl -s -o /dev/null -w '%{http_code}\n' http://grafana:3000
  echo '[Portainer]'; curl -sk -o /dev/null -w '%{http_code}\n' https://portainer:9443
  echo '[Postgres]'; pg_isready -h postgres -p 5432 -U postgres
"

echo -e "\n=== 🌍 External Domain Checks (via Traefik) ==="
for svc in myapp pgadmin prometheus grafana portainer traefik; do
  domain=\"$svc.dai.software\"
  status=$(curl -sk -o /dev/null -w "%{http_code}" https://$domain)
  if [ \"$status\" == \"200\" ] || [ \"$status\" == \"302\" ]; then
    echo -e \"[$svc] ${GREEN}OK ($status)${NC}\"
  else
    echo -e \"[$svc] ${RED}FAIL ($status)${NC}\"
  fi
done

echo -e \"\n✅ Health check complete.\"
