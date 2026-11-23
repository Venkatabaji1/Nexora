# ==============================================================
# NEXORA - DOCKER COMPOSE STOP SCRIPT
# Gracefully stops and cleans up all Nexora containers and networks
# ==============================================================

Write-Host "🛑 Stopping Nexora containers and network..." -ForegroundColor Yellow
docker compose down

Write-Host "✅ All containers stopped successfully." -ForegroundColor Green
