# ==============================================================
# NEXORA - DOCKER COMPOSE LAUNCH SCRIPT
# Builds and starts all microservices, API Gateway, Redis, and Frontend
# ==============================================================

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "🚀 Starting Nexora Full-Stack Microservices in Docker" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# Check if .env exists
if (-not (Test-Path ".env")) {
    Write-Host "⚠️  .env file not found! Copying from .env.example..." -ForegroundColor Yellow
    Copy-Item ".env.example" ".env"
}

# Run Docker Compose
Write-Host "📦 Building and starting containers..." -ForegroundColor Green
docker compose up --build -d

Write-Host "`n✅ Containers started successfully!" -ForegroundColor Green
Write-Host "----------------------------------------------------------" -ForegroundColor Gray
Write-Host "🌐 Storefront UI:       http://localhost:3000" -ForegroundColor White
Write-Host "🚪 Nginx API Gateway:   http://localhost:8000" -ForegroundColor White
Write-Host "🔒 Auth Service:        http://localhost:5001" -ForegroundColor White
Write-Host "📦 Product Service:     http://localhost:5002/docs" -ForegroundColor White
Write-Host "🛒 Order Service:       http://localhost:5003/docs" -ForegroundColor White
Write-Host "🤖 AI Service:          http://localhost:5004/docs" -ForegroundColor White
Write-Host "💾 Redis Cache:         localhost:6379" -ForegroundColor White
Write-Host "----------------------------------------------------------" -ForegroundColor Gray
Write-Host "Run 'docker compose logs -f' to stream container logs." -ForegroundColor Yellow
