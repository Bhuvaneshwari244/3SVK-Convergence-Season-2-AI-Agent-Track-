@echo off
echo ================================================================================
echo Document Synthesis ^& Analysis Agent
echo 3SVK Convergence Season 2 - Track C
echo ================================================================================
echo.

REM Check if .env exists
if not exist .env (
    echo [!] .env file not found!
    echo [*] Copying .env.example to .env...
    copy .env.example .env
    echo.
    echo [!] IMPORTANT: Edit .env and add your OpenAI or Anthropic API key
    echo     Then run this script again.
    echo.
    pause
    exit /b 1
)

REM Check if Docker is running
docker ps >nul 2>&1
if errorlevel 1 (
    echo [!] Docker is not running. Please start Docker Desktop first.
    echo.
    pause
    exit /b 1
)

echo [*] Starting services...
echo.

REM Start Docker services
docker-compose up -d

if errorlevel 1 (
    echo.
    echo [!] Failed to start services. Check Docker logs.
    pause
    exit /b 1
)

echo.
echo ================================================================================
echo Services started successfully!
echo ================================================================================
echo.
echo API Documentation:  http://localhost:8000/docs
echo Health Check:       http://localhost:8000/health
echo.
echo PostgreSQL:         localhost:5432
echo Redis:              localhost:6379
echo.
echo To view logs:       docker-compose logs -f backend
echo To stop services:   docker-compose down
echo.
echo ================================================================================
echo.

REM Wait a bit for services to start
echo [*] Waiting for services to initialize...
timeout /t 5 /nobreak >nul

REM Test health endpoint
echo [*] Testing API...
curl -s http://localhost:8000/health >nul 2>&1
if errorlevel 1 (
    echo [!] API not responding yet. It may still be starting up.
    echo     Try accessing http://localhost:8000/docs in a few moments.
) else (
    echo [+] API is healthy!
    echo.
    echo Opening API documentation in browser...
    start http://localhost:8000/docs
)

echo.
pause
