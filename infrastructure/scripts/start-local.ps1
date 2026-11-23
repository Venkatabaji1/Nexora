# ==============================================================
# NEXORA - LOCAL DEVELOPMENT LAUNCH SCRIPT
# Runs all 4 microservices, the API gateway, and the React frontend locally
# ==============================================================

Write-Host "==========================================================" -ForegroundColor Cyan
Write-Host "🚀 Launching Nexora Microservices in Local Dev Mode" -ForegroundColor Cyan
Write-Host "==========================================================" -ForegroundColor Cyan

# 1. Initialize DB Indexes & Seed SuperAdmin
Write-Host "[1/6] Initializing Database Indexes & Categories..." -ForegroundColor Green
python backend/init_db.py

# 2. Start Auth Service (5001)
Write-Host "[2/6] Starting Auth & User Service on Port 5001..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst; `$env:PYTHONPATH='backend/auth-user-service'; python backend/auth-user-service/app/main.py"

# 3. Start Product Service (5002)
Write-Host "[3/6] Starting Product Service on Port 5002..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst; `$env:PYTHONPATH='backend/product-service'; python -m uvicorn app.main:app --host 0.0.0.0 --port 5002 --reload --app-dir backend/product-service"

# 4. Start Order Service (5003)
Write-Host "[4/6] Starting Order Service on Port 5003..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst; `$env:PYTHONPATH='backend/order-service'; python -m uvicorn app.main:app --host 0.0.0.0 --port 5003 --reload --app-dir backend/order-service"

# 5. Start AI Service (5004)
Write-Host "[5/6] Starting AI Service on Port 5004..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst; `$env:PYTHONPATH='backend/ai-service'; python -m uvicorn app.main:app --host 0.0.0.0 --port 5004 --reload --app-dir backend/ai-service"

# 6. Start API Gateway (8000)
Write-Host "[6/6] Starting Python API Gateway on Port 8000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst; python backend/api-gateway/main.py"

# 7. Start React Frontend (3000)
Write-Host "🎨 Starting React Frontend on Port 3000..." -ForegroundColor Green
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd e:\Shoplyst\frontend; npm run dev"

Write-Host "`n✅ All services launched in background terminals!" -ForegroundColor Cyan
Write-Host "Storefront URL: http://localhost:3000" -ForegroundColor White
Write-Host "API Gateway:    http://localhost:8000" -ForegroundColor White
