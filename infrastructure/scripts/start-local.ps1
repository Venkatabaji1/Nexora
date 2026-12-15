# ==============================================================
# NEXORA - LOCAL DEVELOPMENT LAUNCH SCRIPT
# Runs all 4 microservices, the API gateway, and the React frontend locally
# ==============================================================

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "🚀 Launching Nexora Microservices in Local Dev Mode" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# Locate Virtual Environment Python
$VENV_PYTHON = "e:\Shoplyst\.venv\Scripts\python.exe"
if (Test-Path $VENV_PYTHON) {
    $PY = $VENV_PYTHON
    Write-Host "Using Virtual Environment: $PY" -ForegroundColor Gray
} else {
    $PY = "python"
    Write-Host "Using System Python: python" -ForegroundColor Gray
}

# 1. Initialize DB Indexes & Seed SuperAdmin
Write-Host "[1/6] Initializing Database Indexes & Categories..." -ForegroundColor Green
& $PY backend/init_db.py

# 2. Start Auth Service (5001)
Write-Host "[2/6] Starting Auth & User Service on Port 5001..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst\backend\auth-user-service; & '$PY' app/main.py"

# 3. Start Product Service (5002)
Write-Host "[3/6] Starting Product Service on Port 5002..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst\backend\product-service; & '$PY' -m uvicorn app.main:app --port 5002 --reload"

# 4. Start Order Service (5003)
Write-Host "[4/6] Starting Order Service on Port 5003..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst\backend\order-service; & '$PY' -m uvicorn app.main:app --port 5003 --reload"

# 5. Start AI Service (5004)
Write-Host "[5/6] Starting AI Service on Port 5004..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst\backend\ai-service; & '$PY' -m uvicorn app.main:app --port 5004 --reload"

# 6. Start API Gateway (8000)
Write-Host "[6/6] Starting Python API Gateway on Port 8000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst\backend\api-gateway; & '$PY' main.py"

# 7. Start React Frontend (3000)
Write-Host "🎨 Starting React Frontend on Port 3000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst\frontend; npm run dev"

Write-Host "`n✅ All services launched in background terminals!" -ForegroundColor Cyan
Write-Host "Storefront URL: http://localhost:3000" -ForegroundColor White
Write-Host "API Gateway:    http://localhost:8000" -ForegroundColor White
