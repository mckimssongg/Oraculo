@echo off
setlocal
@REM Generado con gpt, cualquier error me absisto de lo que pase
echo ========================================================
echo      INICIANDO PROTOCOLO DE DESPLIEGUE: ORACULO
echo ========================================================

:: 1. Verificar Docker
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERROR] Docker no esta corriendo. Por favor inicia Docker Desktop.
    pause
    exit /b 1
)

:: 2. Limpieza
echo [INFO] Deteniendo contenedores previos...
docker-compose down

:: 3. Construccion y Arranque
echo [INFO] Levantando servicios...
docker-compose up --build -d
if %errorlevel% neq 0 (
    echo [ERROR] Fallo al levantar los contenedores. Revisa los logs de Docker.
    pause
    exit /b 1
)

:: 4. Espera de Seguridad (DB Init)
echo [INFO] Esperando a que la Base de Datos este lista...
timeout /t 10 /nobreak >nul

:: 5. Migraciones
echo [INFO] Aplicando migraciones de base de datos...
docker-compose exec -T web python manage.py migrate

:: 6. Superusuario (Idempotente)
echo [INFO] Verificando/Creando Superusuario ...
docker-compose exec -T web python manage.py shell -c "from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.filter(username='admin').exists() or User.objects.create_superuser('admin', 'admin@example.com', 'admin')"

echo.
echo ========================================================
echo [EXITO] ORACULO ACTIVO
echo.
echo Frontend: http://localhost:8080
echo Backend:  http://localhost:8000
echo Admin:    http://localhost:8000/admin (User: admin / Pass: admin)
echo ========================================================
echo.
pause
