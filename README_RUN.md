# 🚀 Ejecución del Oráculo de Flujo de Caja

## Requisitos Previos
- **Docker Desktop** instalado y corriendo.

## Instrucciones (Windows)
ejecuta desde la terminal:
```powershell
.\setup.bat
```

## Instrucciones (Manual)

1.  **Levantar servicios**:
    ```bash
    docker-compose up --build -d
    ```
2.  **Aplicar migraciones**:
    ```bash
    docker-compose exec web python manage.py migrate
    ```
3.  **Crear superusuario**:
    ```bash
    docker-compose exec web python manage.py createsuperuser
    ```

## Accesos
- **Frontend**: [http://localhost:8080](http://localhost:8080)
- **Backend API**: [http://localhost:8000/api/v1/](http://localhost:8000/api/v1/)
- **Admin Panel**: [http://localhost:8000/admin](http://localhost:8000/admin)
