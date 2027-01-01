#!/usr/bin/env bash

echo "========================================"
echo " SAMIMAI PRODUCTION HEALTH CHECK"
echo "========================================"

echo ""
echo "SYSTEM SERVICES"
echo "---------------"

for service in nginx docker rag-api; do
    echo "$service: $(systemctl is-active "$service")"
done

echo ""
echo "DOCKER CONTAINERS"
echo "-----------------"

docker ps --format "table {{.Names}}\t{{.Status}}"

echo ""
echo "APPLICATION HEALTH"
echo "------------------"

curl -sS --max-time 15 \
    --unix-socket /run/rag-api/uvicorn.sock \
    http://localhost/health \
    | python3 -m json.tool

echo ""
echo "WEBSITE STATUS"
echo "--------------"

for domain in api.samimai.in chat.samimai.in; do

    curl -sS --max-time 15 \
        -o /dev/null \
        -w "$domain: %{http_code}\n" \
        "https://$domain/"

done

echo ""
echo "DATABASE"
echo "--------"

docker exec rag-postgres \
    pg_isready -U raguser -d ragdb

echo ""
echo "VALKEY"
echo "------"

docker exec rag-valkey valkey-cli ping

echo ""
echo "OLLAMA MODELS"
echo "-------------"

docker exec rag-ollama ollama list

echo ""
echo "PROMETHEUS"
echo "----------"

curl -sS --max-time 5 \
    http://127.0.0.1:9090/-/healthy

echo ""
echo "GRAFANA"
echo "-------"

curl -sS --max-time 5 \
    http://127.0.0.1:3000/api/health

echo ""
echo ""
echo "DISK"
echo "----"

df -h /data

echo ""
echo "MEMORY"
echo "------"

free -h

echo ""
echo "LATEST BACKUPS"
echo "--------------"

ls -1dt /data/backups/daily/*/ 2>/dev/null | head -3

echo ""
echo "========================================"
echo " HEALTH CHECK COMPLETED"
echo "========================================"
